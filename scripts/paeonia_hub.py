#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
"""Zero-dependency PaeoniaOS flagship hub CLI and workspace bootstrapper.

Consumes authoritative PaeoniaOS/devices/catalog/devices.json when available
and falls back cleanly to synced manifests/devices.toml offline.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

if __package__:
    from . import hub_catalog, hub_planner, hub_safety
else:
    import hub_catalog  # type: ignore[no-redef]
    import hub_planner  # type: ignore[no-redef]
    import hub_safety  # type: ignore[no-redef]

# Re-export public API symbols for full backward compatibility.
REPO_ROOT = hub_catalog.REPO_ROOT
HOST_DEPS = hub_planner.HOST_DEPS
VALID_LAYOUTS = hub_safety.VALID_LAYOUTS
ValidationError = hub_safety.ValidationError
is_private_repo_slug = hub_safety.is_private_repo_slug
check_host_dependencies = hub_planner.check_host_dependencies
validate_device_id = hub_safety.validate_device_id
validate_repo_slug = hub_safety.validate_repo_slug
repo_slug_to_url = hub_safety.repo_slug_to_url
validate_repo_url = hub_safety.validate_repo_url
validate_branch = hub_safety.validate_branch
resolve_safe_path = hub_safety.resolve_safe_path
build_clone_command = hub_safety.build_clone_command
load_components = hub_catalog.load_components
load_devices = hub_catalog.load_devices
find_device = hub_catalog.find_device
find_soc = hub_catalog.find_soc
build_init_plan = hub_planner.build_init_plan
execute_init_plan = hub_planner.execute_init_plan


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
        print(f"Missing required dependencies: {', '.join(report['missing_required'])}", file=sys.stderr)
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
        print(f"{comp['id']:<22} {comp['layer']:<15} {comp['license']:<14} {sync_flag:<8} {comp['repo']}")
    return 0


def _cmd_list_devices(args: argparse.Namespace) -> int:
    cat_arg = Path(args.catalog) if getattr(args, "catalog", None) else None
    data = load_devices(REPO_ROOT, catalog_path=cat_arg)
    devices = data.get("device", [])
    if args.soc:
        devices = [d for d in devices if d.get("soc") == args.soc]
    if args.tier:
        devices = [d for d in devices if d.get("status_tier") == args.tier]
    if args.json:
        print(json.dumps({"socs": data.get("soc", []), "devices": devices}, indent=2, ensure_ascii=False))
        return 0
    print(f"PaeoniaOS Active Device Matrix ({len(data.get('soc', []))} SoCs / {len(devices)} shown devices):")
    print(f"{'DEVICE ID':<24} {'SOC':<22} {'TIER':<11} {'FORM':<8} MODEL")
    print("-" * 100)
    for dev in devices:
        print(f"{dev['id']:<24} {dev['soc']:<22} {dev['status_tier']:<11} {dev['form_factor']:<8} {dev['model']}")
    return 0


def _cmd_show(args: argparse.Namespace) -> int:
    cat_arg = Path(args.catalog) if getattr(args, "catalog", None) else None
    data = load_devices(REPO_ROOT, catalog_path=cat_arg)
    dev = find_device(data, args.device)
    soc = find_soc(data, dev["soc"])
    payload: dict[str, Any] = {"device": dev, "soc": soc}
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
    ext = dev.get("external_upstream") or soc.get("external_upstream")
    if isinstance(ext, dict):
        print(f"External Upstream: {ext['org']}/{ext['repo']} ({ext['url']})")
    print(f"Notes:       {dev['notes']}")
    return 0


def _cmd_init(args: argparse.Namespace) -> int:
    cat_arg = Path(args.catalog) if getattr(args, "catalog", None) else None
    plan = build_init_plan(
        repo_root=REPO_ROOT,
        device_id=args.device,
        workspace=Path(args.workspace),
        layout=args.layout,
        include_private=args.include_private,
        depth=args.depth,
        catalog_path=cat_arg,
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
    if isinstance(plan.get("external_upstream"), dict):
        ext = plan["external_upstream"]
        print(f"  External:  {ext['org']}/{ext['repo']} ({ext['url']})")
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


VALID_HYGIENE_PROFILES = ("auto", "default", "docs", "core", "recovery", "plugin", "org")


def _validate_gate_script_under(base: Path) -> Path | None:
    """Validate base/scripts/hygiene_gate.py segment-by-segment against symlink escapes."""
    scripts_dir = base / "scripts"
    script = scripts_dir / "hygiene_gate.py"
    if os.path.islink(scripts_dir):
        raise ValidationError(f"Symlink hygiene gate scripts directory rejected: {scripts_dir}")
    if os.path.islink(script):
        raise ValidationError(f"Symlink hygiene gate script rejected: {script}")
    if not os.path.lexists(script):
        return None
    if not script.is_file():
        raise ValidationError(f"Hygiene gate script is not a regular file: {script}")
    base_resolved = base.resolve()
    script_resolved = script.resolve()
    try:
        script_resolved.relative_to(base_resolved)
    except ValueError as exc:
        raise ValidationError(f"Hygiene gate script escapes gate repository root: {script}") from exc
    return script_resolved


def _resolve_hygiene_gate_script(gate_repo: Path | None) -> Path | None:
    """Locate PaeoniaOS/.github/scripts/hygiene_gate.py without duplicating any rule logic."""
    if gate_repo is not None:
        return _validate_gate_script_under(gate_repo)
    if "PAEONIA_ORG_GITHUB_DIR" in os.environ:
        env_dir = os.environ.get("PAEONIA_ORG_GITHUB_DIR", "").strip()
        if not env_dir:
            return None
        return _validate_gate_script_under(Path(env_dir))
    for base in (REPO_ROOT.parent / ".github", REPO_ROOT.parent / "PaeoniaOS" / ".github"):
        resolved = _validate_gate_script_under(base)
        if resolved is not None:
            return resolved
    return None


def _cmd_hygiene(args: argparse.Namespace) -> int:
    gate_arg = Path(args.gate_repo) if args.gate_repo else None
    gate_script = _resolve_hygiene_gate_script(gate_arg)
    if gate_script is None:
        print(
            "error: unable to locate PaeoniaOS/.github/scripts/hygiene_gate.py.\n"
            "hint: clone https://github.com/PaeoniaOS/.github into ../.github, "
            "or pass --gate-repo <dir> / set PAEONIA_ORG_GITHUB_DIR=<dir>.",
            file=sys.stderr,
        )
        return 1

    target = Path(os.path.abspath(args.target))
    cmd = [sys.executable, "-O", "-B", str(gate_script), "--root", str(target), "--profile", args.profile]
    if args.no_dco:
        cmd.append("--no-dco")
    if args.all_commits:
        cmd.append("--all-commits")
    if args.incubation_mode:
        cmd.append("--incubation-mode")
    if args.json:
        cmd.append("--json")
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(cmd, env=env, check=False)
    return int(proc.returncode)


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

    p_dev = sub.add_parser("list-devices", help="List confirmed active devices from SSOT catalog")
    p_dev.add_argument("--catalog", default=None, help="Explicit path to PaeoniaOS/devices catalog/devices.json")
    p_dev.add_argument("--soc", help="Filter by SoC ID (e.g. xiaomi-xring-o1)")
    p_dev.add_argument("--tier", choices=("stage3", "stage1-2", "incubating"), help="Filter by engineering status tier")
    p_dev.add_argument("--json", action="store_true", help="Emit JSON output")
    p_dev.set_defaults(func=_cmd_list_devices)

    p_show = sub.add_parser("show", help="Show detailed 2+2 repository mapping for a device")
    p_show.add_argument("device", help="Device identifier in '<vendor>/<codename>' form")
    p_show.add_argument("--catalog", default=None, help="Explicit path to PaeoniaOS/devices catalog/devices.json")
    p_show.add_argument("--json", action="store_true", help="Emit JSON output")
    p_show.set_defaults(func=_cmd_show)

    p_init = sub.add_parser("init", help="Plan or initialize a device workspace")
    p_init.add_argument("--device", required=True, help="Device identifier (<vendor>/<codename>)")
    p_init.add_argument("--catalog", default=None, help="Explicit path to PaeoniaOS/devices catalog/devices.json")
    p_init.add_argument("--workspace", default="./workspace", help="Target workspace directory (default: ./workspace)")
    p_init.add_argument("--layout", choices=VALID_LAYOUTS, default="standard", help="Workspace layout: standard or ohos-symlink")
    p_init.add_argument("--include-private", action="store_true", help="Include private incubation/firmware repositories")
    p_init.add_argument("--depth", type=int, default=None, help="Optional shallow clone depth")
    mode = p_init.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", default=True, help="Print checkout plan without cloning (default)")
    mode.add_argument("--execute", action="store_true", default=False, help="Execute git clone commands and symlink creation")
    p_init.add_argument("--json", action="store_true", help="Emit JSON output")
    p_init.set_defaults(func=_cmd_init)

    p_hyg = sub.add_parser("hygiene", help="Delegate repository hygiene & DCO 1.1 check to PaeoniaOS/.github")
    p_hyg.add_argument("--target", default=".", help="Target repository directory to scan (default: .)")
    p_hyg.add_argument(
        "--profile",
        default="auto",
        choices=VALID_HYGIENE_PROFILES,
        help="Hygiene profile passed to hygiene_gate.py (default: auto)",
    )
    p_hyg.add_argument("--gate-repo", default=None, help="Explicit path to local PaeoniaOS/.github checkout")
    p_hyg.add_argument("--no-dco", action="store_true", help="Skip Git DCO 1.1 commit sign-off check")
    p_hyg.add_argument("--all-commits", action="store_true", help="Check DCO 1.1 across full Git history")
    p_hyg.add_argument("--incubation-mode", action="store_true", help="Pass --incubation-mode to hygiene_gate.py")
    p_hyg.add_argument("--json", action="store_true", help="Emit JSON output")
    p_hyg.set_defaults(func=_cmd_hygiene)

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
