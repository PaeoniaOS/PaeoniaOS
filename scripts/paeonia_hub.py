#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Zero-dependency PaeoniaOS flagship hub CLI and workspace bootstrapper.

Reads declarative catalogs under manifests/ (components.toml, devices.toml,
default.xml) using Python 3.11+ standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parent.parent

DEVICE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*/[a-z0-9][a-z0-9._-]*$")
REPO_SLUG_RE = re.compile(r"^(?:PaeoniaOS|PaeoniaOS-Devices)/[A-Za-z0-9][A-Za-z0-9._-]*$")
REPO_URL_RE = re.compile(
    r"^https://github\.com/(?:PaeoniaOS|PaeoniaOS-Devices)/[A-Za-z0-9][A-Za-z0-9._-]*\.git$"
)
BRANCH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
VALID_LAYOUTS = ("standard", "ohos-symlink")
PRIVATE_ONLY_SUFFIXES = ("-firmware", "-dev", "-private", "-overlay")
PRIVATE_ONLY_SLUGS = frozenset({"PaeoniaOS-Devices/qualcomm-common"})

HOST_DEPS: tuple[tuple[str, bool, str], ...] = (
    ("git", True, "Clone and update PaeoniaOS repositories"),
    ("python3", True, "Run ./paeonia, builder, gki-sdk, and hygiene checks"),
    ("make", False, "Build recovery, plugin, and kernel overlay targets"),
    ("clang", False, "Compile C/C++ host sanitizers and recovery targets"),
    ("dtc", False, "Compile DeviceTree (.dts/.dtbo) overlays"),
    ("repo", False, "Optional Google repo multi-repository sync"),
    ("mkfs.erofs", False, "Build read-only EROFS partition images"),
    ("fastboot", False, "Flash inactive slots on unlocked test hardware"),
    ("hdc", False, "OpenHarmony device shell and log capture"),
)


def is_private_repo_slug(slug: str, visibility: str) -> bool:
    """Return True if a repository must be treated as private unless --include-private is set."""
    if visibility != "public":
        return True
    if slug in PRIVATE_ONLY_SLUGS:
        return True
    return slug.endswith(PRIVATE_ONLY_SUFFIXES)


def check_host_dependencies(
    which_fn: Callable[[str], str | None] = shutil.which,
) -> dict[str, Any]:
    """Inspect required and optional host tools without mutating system state."""
    items: list[dict[str, Any]] = []
    missing_required: list[str] = []
    for tool, required, purpose in HOST_DEPS:
        resolved = which_fn(tool)
        present = resolved is not None
        if required and not present:
            missing_required.append(tool)
        items.append(
            {
                "tool": tool,
                "required": required,
                "present": present,
                "path": resolved,
                "purpose": purpose,
            }
        )
    return {
        "ok": len(missing_required) == 0,
        "missing_required": missing_required,
        "dependencies": items,
    }


class ValidationError(ValueError):
    """Raised when a manifest entry, device identifier, URL, or path fails safety checks."""


def validate_device_id(device_id: str) -> str:
    """Validate '<vendor>/<codename>' and reject traversal or option-like tokens."""
    if not isinstance(device_id, str):
        raise ValidationError("Device identifier must be a string")
    value = device_id.strip()
    if (
        not value
        or value.startswith("-")
        or ".." in value
        or "\\" in value
        or not DEVICE_ID_RE.fullmatch(value)
    ):
        raise ValidationError(
            f"Invalid device identifier {device_id!r}; expected '<vendor>/<codename>'"
        )
    return value


def validate_repo_slug(slug: str) -> str:
    """Validate an organization/repository slug."""
    if not isinstance(slug, str) or not REPO_SLUG_RE.fullmatch(slug) or ".." in slug:
        raise ValidationError(f"Invalid repository slug: {slug!r}")
    return slug


def repo_slug_to_url(slug: str) -> str:
    """Convert a validated '<org>/<repo>' slug into an HTTPS Git clone URL."""
    clean = validate_repo_slug(slug)
    return validate_repo_url(f"https://github.com/{clean}.git")


def validate_repo_url(url: str) -> str:
    """Allow only HTTPS clone URLs inside PaeoniaOS or PaeoniaOS-Devices."""
    if not isinstance(url, str):
        raise ValidationError("Repository URL must be a string")
    value = url.strip()
    if (
        not value
        or value.startswith("-")
        or ".." in value
        or not REPO_URL_RE.fullmatch(value)
    ):
        raise ValidationError(f"Disallowed repository URL: {url!r}")
    return value


def validate_branch(branch: str) -> str:
    """Validate a Git branch name against option injection and path traversal."""
    if not isinstance(branch, str):
        raise ValidationError("Branch name must be a string")
    value = branch.strip()
    if (
        not value
        or value.startswith("-")
        or ".." in value
        or value.endswith("/")
        or "//" in value
        or not BRANCH_RE.fullmatch(value)
    ):
        raise ValidationError(f"Invalid Git branch name: {branch!r}")
    return value


def resolve_safe_path(workspace_root: Path, relative_path: str) -> Path:
    """Resolve a relative path strictly inside workspace_root."""
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValidationError("Target relative path must be non-empty")
    if relative_path.startswith(("/", "\\", "-")) or "\\" in relative_path:
        raise ValidationError(f"Disallowed target path: {relative_path!r}")
    parts = Path(relative_path).parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        raise ValidationError(f"Path traversal rejected: {relative_path!r}")

    root_resolved = workspace_root.resolve()
    candidate = (root_resolved / relative_path).resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError as exc:
        raise ValidationError(
            f"Target path {relative_path!r} escapes workspace {root_resolved}"
        ) from exc
    if candidate == root_resolved:
        raise ValidationError(f"Target path {relative_path!r} must be a subdirectory")
    return candidate


def build_clone_command(
    url: str,
    dest: Path,
    branch: str = "main",
    depth: int | None = None,
) -> list[str]:
    """Construct a git clone argv list guarded by the '--' option terminator."""
    safe_url = validate_repo_url(url)
    safe_branch = validate_branch(branch)
    dest_str = str(dest)
    if not dest_str or dest_str.startswith("-"):
        raise ValidationError(f"Unsafe clone destination: {dest_str!r}")
    cmd = ["git", "clone", "--branch", safe_branch]
    if depth is not None:
        if not isinstance(depth, int) or depth <= 0:
            raise ValidationError(f"Invalid clone depth: {depth!r}")
        cmd.extend(["--depth", str(depth)])
    cmd.extend(["--", safe_url, dest_str])
    return cmd


def load_components(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    path = repo_root / "manifests" / "components.toml"
    with path.open("rb") as fh:
        return tomllib.load(fh)


def load_devices(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    path = repo_root / "manifests" / "devices.toml"
    with path.open("rb") as fh:
        return tomllib.load(fh)


def find_device(devices_data: dict[str, Any], device_id: str) -> dict[str, Any]:
    clean_id = validate_device_id(device_id)
    for item in devices_data.get("device", []):
        if item.get("id") == clean_id:
            return item
    raise ValidationError(f"Unknown device {clean_id!r}; run './paeonia list-devices'")


def find_soc(devices_data: dict[str, Any], soc_id: str) -> dict[str, Any]:
    for item in devices_data.get("soc", []):
        if item.get("id") == soc_id:
            return item
    raise ValidationError(f"Unknown SoC {soc_id!r} in manifests/devices.toml")


def build_init_plan(
    repo_root: Path,
    device_id: str,
    workspace: Path,
    layout: str = "standard",
    include_private: bool = False,
    depth: int | None = None,
) -> dict[str, Any]:
    """Build a deterministic, path-bounded workspace checkout plan for a device."""
    if layout not in VALID_LAYOUTS:
        raise ValidationError(
            f"Unsupported layout {layout!r}; expected one of {', '.join(VALID_LAYOUTS)}"
        )

    components_data = load_components(repo_root)
    devices_data = load_devices(repo_root)
    device = find_device(devices_data, device_id)
    soc = find_soc(devices_data, device["soc"])

    ws_root = workspace.resolve()
    checkouts: list[dict[str, Any]] = []
    skipped_private: list[dict[str, Any]] = []
    seen_repos: set[str] = set()

    def add_repo(
        *,
        role: str,
        repo: str,
        rel_path: str,
        visibility: str,
        branch: str = "main",
    ) -> None:
        clean_slug = validate_repo_slug(repo)
        if clean_slug in seen_repos:
            return
        seen_repos.add(clean_slug)
        url = repo_slug_to_url(clean_slug)
        dest = resolve_safe_path(ws_root, rel_path)
        cmd = build_clone_command(url=url, dest=dest, branch=branch, depth=depth)
        effective_visibility = (
            visibility if not is_private_repo_slug(clean_slug, visibility) else (
                visibility if visibility != "public" else "private"
            )
        )
        entry = {
            "role": role,
            "repo": clean_slug,
            "visibility": effective_visibility,
            "branch": branch,
            "relative_path": rel_path,
            "destination": str(dest),
            "url": url,
            "command": cmd,
        }
        if is_private_repo_slug(clean_slug, visibility) and not include_private:
            skipped_private.append(entry)
            return
        checkouts.append(entry)

    for comp in components_data.get("component", []):
        if not comp.get("default_sync", False):
            continue
        add_repo(
            role=f"component:{comp['id']}",
            repo=comp["repo"],
            rel_path=comp["path"],
            visibility=comp.get("visibility", "public"),
            branch=comp.get("default_branch", "main"),
        )

    bsp_slug = device["bsp_repo"]
    kernel_slug = device["kernel_repo"]
    overlay_slug = device["overlay_repo"]
    firmware_slug = device["firmware_repo"]
    common_slug = device.get("common_repo") or soc.get("common_repo")

    bsp_rel = f"silicon/{bsp_slug.split('/', 1)[1]}"
    kernel_rel = f"silicon/{kernel_slug.split('/', 1)[1]}"
    overlay_rel = f"boards/{overlay_slug.split('/', 1)[1]}"
    firmware_rel = f"firmware/{firmware_slug.split('/', 1)[1]}"

    add_repo(
        role="silicon:bsp",
        repo=bsp_slug,
        rel_path=bsp_rel,
        visibility=device["bsp_visibility"],
    )
    add_repo(
        role="silicon:kernel",
        repo=kernel_slug,
        rel_path=kernel_rel,
        visibility=device["kernel_visibility"],
    )
    if common_slug:
        add_repo(
            role="silicon:common",
            repo=common_slug,
            rel_path=f"silicon/{common_slug.split('/', 1)[1]}",
            visibility="private",
        )
    add_repo(
        role="device:overlay",
        repo=overlay_slug,
        rel_path=overlay_rel,
        visibility=device["overlay_visibility"],
    )
    add_repo(
        role="device:firmware",
        repo=firmware_slug,
        rel_path=firmware_rel,
        visibility=device["firmware_visibility"],
    )

    symlinks: list[dict[str, str]] = []
    if layout == "ohos-symlink":
        checked_rel = {item["relative_path"] for item in checkouts}
        link_specs = [
            (f"ohos-soc/device/board/{device['vendor']}/{device['codename']}", overlay_rel),
            (f"ohos-soc/device/soc/{soc['vendor']}/{soc['family']}", bsp_rel),
            (f"ohos-soc/kernel/linux/{soc['family']}", kernel_rel),
            ("ohos-soc/kernel/ohos-kernel-drivers", "kernel/ohos-kernel-drivers"),
            ("ohos-soc/third_party/mesa-ohos", "graphics/mesa-ohos"),
        ]
        for link_rel, target_rel in link_specs:
            if target_rel not in checked_rel:
                continue
            link_path = resolve_safe_path(ws_root, link_rel)
            target_path = resolve_safe_path(ws_root, target_rel)
            rel_target = os.path.relpath(target_path, start=link_path.parent)
            symlinks.append(
                {
                    "link_relative": link_rel,
                    "link_path": str(link_path),
                    "target_relative": target_rel,
                    "symlink_target": rel_target,
                }
            )

    return {
        "device": device["id"],
        "model": device["model"],
        "soc": soc["id"],
        "team": device["team"],
        "layout": layout,
        "workspace": str(ws_root),
        "include_private": include_private,
        "depth": depth,
        "checkouts": checkouts,
        "skipped_private": skipped_private,
        "symlinks": symlinks,
    }


def execute_init_plan(
    plan: dict[str, Any],
    runner: Callable[..., Any] = subprocess.run,
) -> list[dict[str, Any]]:
    """Execute a previously validated checkout plan."""
    ws_root = Path(plan["workspace"]).resolve()
    ws_root.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []

    for item in plan["checkouts"]:
        dest = resolve_safe_path(ws_root, item["relative_path"])
        if dest.exists():
            results.append(
                {"repo": item["repo"], "destination": str(dest), "status": "exists"}
            )
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        cmd = build_clone_command(
            url=item["url"],
            dest=dest,
            branch=item["branch"],
            depth=plan.get("depth"),
        )
        proc = runner(cmd, check=False)
        rc = getattr(proc, "returncode", 0)
        if rc != 0:
            raise RuntimeError(f"git clone failed (exit {rc}) for {item['repo']}")
        results.append(
            {"repo": item["repo"], "destination": str(dest), "status": "cloned"}
        )

    for link in plan["symlinks"]:
        link_path = resolve_safe_path(ws_root, link["link_relative"])
        target_path = resolve_safe_path(ws_root, link["target_relative"])
        link_path.parent.mkdir(parents=True, exist_ok=True)
        if link_path.is_symlink() or link_path.exists():
            continue
        rel_target = os.path.relpath(target_path, start=link_path.parent)
        os.symlink(rel_target, link_path)
        results.append(
            {
                "symlink": link["link_relative"],
                "target": rel_target,
                "status": "linked",
            }
        )

    return results


def _cmd_check_deps(args: argparse.Namespace) -> int:
    report = check_host_dependencies()
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ok"] else 1
    print("PaeoniaOS Host Dependency Check:")
    print(f"{'TOOL':<14} {'LEVEL':<10} {'STATUS':<10} PATH / PURPOSE")
    print("-" * 88)
    for item in report["dependencies"]:
        level = "required" if item["required"] else "optional"
        status = "OK" if item["present"] else "MISSING"
        detail = item["path"] if item["present"] else item["purpose"]
        print(f"{item['tool']:<14} {level:<10} {status:<10} {detail}")
    if not report["ok"]:
        print(
            f"Missing required dependencies: {', '.join(report['missing_required'])}",
            file=sys.stderr,
        )
        return 1
    return 0


def _cmd_list_components(args: argparse.Namespace) -> int:
    data = load_components(REPO_ROOT)
    components = data.get("component", [])
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    print(f"PaeoniaOS Core & Shared Components ({len(components)} repositories):")
    print(f"{'ID':<22} {'LAYER':<15} {'LICENSE':<14} {'DEFAULT':<8} REPOSITORY")
    print("-" * 88)
    for comp in components:
        sync_flag = "yes" if comp.get("default_sync") else "opt"
        print(
            f"{comp['id']:<22} {comp['layer']:<15} {comp['license']:<14} "
            f"{sync_flag:<8} {comp['repo']}"
        )
    return 0


def _cmd_list_devices(args: argparse.Namespace) -> int:
    data = load_devices(REPO_ROOT)
    devices = data.get("device", [])
    if args.soc:
        devices = [d for d in devices if d.get("soc") == args.soc]
    if args.tier:
        devices = [d for d in devices if d.get("status_tier") == args.tier]
    if args.json:
        print(json.dumps({"socs": data.get("soc", []), "devices": devices}, indent=2, ensure_ascii=False))
        return 0
    print(
        f"PaeoniaOS Active Device Matrix ({len(data.get('soc', []))} SoCs / "
        f"{len(devices)} shown devices):"
    )
    print(f"{'DEVICE ID':<24} {'SOC':<22} {'TIER':<11} {'FORM':<8} MODEL")
    print("-" * 100)
    for dev in devices:
        print(
            f"{dev['id']:<24} {dev['soc']:<22} {dev['status_tier']:<11} "
            f"{dev['form_factor']:<8} {dev['model']}"
        )
    return 0


def _cmd_show(args: argparse.Namespace) -> int:
    data = load_devices(REPO_ROOT)
    dev = find_device(data, args.device)
    soc = find_soc(data, dev["soc"])
    payload = {"device": dev, "soc": soc}
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0
    print(f"Device:      {dev['model']} ({dev['id']})")
    print(f"Chinese:     {dev['model_zh']}")
    print(f"Form Factor: {dev['form_factor']}")
    print(f"SoC:         {soc['name']} [{soc['id']}]")
    print(f"Stage:       {dev['stage']}")
    print(f"Team:        @{dev['team']}")
    print(f"Maintainers: {', '.join('@' + m for m in dev['maintainers'])}")
    print("2+2 Repositories:")
    print(f"  BSP:       https://github.com/{dev['bsp_repo']} ({dev['bsp_visibility']})")
    print(f"  Kernel:    https://github.com/{dev['kernel_repo']} ({dev['kernel_visibility']})")
    if dev.get("common_repo"):
        print(f"  Common:    https://github.com/{dev['common_repo']} (private)")
    print(f"  Overlay:   https://github.com/{dev['overlay_repo']} ({dev['overlay_visibility']})")
    print(f"  Firmware:  https://github.com/{dev['firmware_repo']} ({dev['firmware_visibility']})")
    print(f"Notes:       {dev['notes']}")
    return 0


def _cmd_init(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace)
    plan = build_init_plan(
        repo_root=REPO_ROOT,
        device_id=args.device,
        workspace=workspace,
        layout=args.layout,
        include_private=args.include_private,
        depth=args.depth,
    )
    if args.execute:
        results = execute_init_plan(plan)
        if args.json:
            print(json.dumps({"mode": "execute", "plan": plan, "results": results}, indent=2, ensure_ascii=False))
            return 0
        print(f"Initialized workspace for {plan['device']} at {plan['workspace']}:")
        for row in results:
            print(" ", row)
        return 0

    if args.json:
        print(json.dumps({"mode": "dry-run", "plan": plan}, indent=2, ensure_ascii=False))
        return 0

    print(f"[DRY-RUN] Workspace plan for {plan['model']} ({plan['device']})")
    print(f"  Workspace: {plan['workspace']}")
    print(f"  Layout:    {plan['layout']}")
    print(f"  Team:      @{plan['team']}")
    print(f"  Checkouts ({len(plan['checkouts'])} repositories):")
    for item in plan["checkouts"]:
        print(f"    - [{item['role']}] ({item['visibility']}) {item['repo']} -> {item['relative_path']}")
        print(f"      $ {' '.join(item['command'])}")
    if plan["skipped_private"]:
        print(
            f"  Skipped private repositories ({len(plan['skipped_private'])}; "
            "pass --include-private if you have org member access):"
        )
        for item in plan["skipped_private"]:
            print(f"    - [{item['role']}] ({item['visibility']}) {item['repo']} -> {item['relative_path']}")
    if plan["symlinks"]:
        print(f"  OHOS Symlink Layout ({len(plan['symlinks'])} links):")
        for link in plan["symlinks"]:
            print(f"    - {link['link_relative']} -> {link['symlink_target']}")
    print("Re-run with --execute to perform the checkout.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="paeonia",
        description="PaeoniaOS flagship hub CLI and multi-SoC workspace bootstrapper",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_deps = sub.add_parser("check-deps", help="Verify required and optional host tools")
    p_deps.add_argument("--json", action="store_true", help="Emit JSON output")
    p_deps.set_defaults(func=_cmd_check_deps)

    p_comp = sub.add_parser("list-components", help="List core and shared pool repositories")
    p_comp.add_argument("--json", action="store_true", help="Emit JSON output")
    p_comp.set_defaults(func=_cmd_list_components)

    p_dev = sub.add_parser("list-devices", help="List confirmed active devices (10 SoCs / 14 devices)")
    p_dev.add_argument("--soc", help="Filter by SoC ID (e.g. xiaomi-xring-o1)")
    p_dev.add_argument(
        "--tier",
        choices=("stage3", "stage1-2", "incubating"),
        help="Filter by engineering status tier",
    )
    p_dev.add_argument("--json", action="store_true", help="Emit JSON output")
    p_dev.set_defaults(func=_cmd_list_devices)

    p_show = sub.add_parser("show", help="Show detailed 2+2 repository mapping for a device")
    p_show.add_argument("device", help="Device identifier in '<vendor>/<codename>' form")
    p_show.add_argument("--json", action="store_true", help="Emit JSON output")
    p_show.set_defaults(func=_cmd_show)

    p_init = sub.add_parser("init", help="Plan or initialize a device workspace")
    p_init.add_argument("--device", required=True, help="Device identifier (<vendor>/<codename>)")
    p_init.add_argument(
        "--workspace",
        default="./workspace",
        help="Target workspace directory (default: ./workspace)",
    )
    p_init.add_argument(
        "--layout",
        choices=VALID_LAYOUTS,
        default="standard",
        help="Workspace layout: standard or ohos-symlink",
    )
    p_init.add_argument(
        "--include-private",
        action="store_true",
        help="Include private incubation/firmware repositories (requires org membership)",
    )
    p_init.add_argument("--depth", type=int, default=None, help="Optional shallow clone depth")
    mode = p_init.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Print checkout plan without cloning (default)",
    )
    mode.add_argument(
        "--execute",
        action="store_true",
        default=False,
        help="Execute git clone commands and symlink creation",
    )
    p_init.add_argument("--json", action="store_true", help="Emit JSON output")
    p_init.set_defaults(func=_cmd_init)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValidationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
