#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
"""Host dependency checker, workspace checkout planner, and plan executor."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Callable

if __package__:
    from . import hub_catalog, hub_safety
else:
    import hub_catalog  # type: ignore[no-redef]
    import hub_safety  # type: ignore[no-redef]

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


def _plan_ohos_symlinks(
    layout: str,
    ws_root: Path,
    device: dict[str, Any],
    soc: dict[str, Any],
    checkouts: list[dict[str, Any]],
    bsp_rel: str,
    kernel_rel: str,
    overlay_rel: str,
) -> list[dict[str, str]]:
    if layout != "ohos-symlink":
        return []
    checked_rel = {item["relative_path"] for item in checkouts}
    link_specs = [
        (f"ohos-soc/device/board/{device['vendor']}/{device['codename']}", overlay_rel),
        (f"ohos-soc/device/soc/{soc['vendor']}/{soc['family']}", bsp_rel),
        (f"ohos-soc/kernel/linux/{soc['family']}", kernel_rel),
        ("ohos-soc/kernel/ohos-kernel-drivers", "kernel/ohos-kernel-drivers"),
        ("ohos-soc/third_party/mesa-ohos", "graphics/mesa-ohos"),
    ]
    symlinks: list[dict[str, str]] = []
    for link_rel, target_rel in link_specs:
        if target_rel not in checked_rel:
            continue
        link_path = hub_safety.resolve_safe_path(ws_root, link_rel)
        target_path = hub_safety.resolve_safe_path(ws_root, target_rel)
        rel_target = os.path.relpath(target_path, start=link_path.parent)
        symlinks.append(
            {
                "link_relative": link_rel,
                "link_path": str(link_path),
                "target_relative": target_rel,
                "symlink_target": rel_target,
            }
        )
    return symlinks


def build_init_plan(
    repo_root: Path,
    device_id: str,
    workspace: Path,
    layout: str = "standard",
    include_private: bool = False,
    depth: int | None = None,
    *,
    catalog_path: Path | None = None,
) -> dict[str, Any]:
    """Build a deterministic, path-bounded workspace checkout plan for a device."""
    if layout not in hub_safety.VALID_LAYOUTS:
        raise hub_safety.ValidationError(
            f"Unsupported layout {layout!r}; expected one of {', '.join(hub_safety.VALID_LAYOUTS)}"
        )

    components_data = hub_catalog.load_components(repo_root)
    devices_data = hub_catalog.load_devices(repo_root, catalog_path=catalog_path)
    device = hub_catalog.find_device(devices_data, device_id)
    soc = hub_catalog.find_soc(devices_data, device["soc"])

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
        clean_slug = hub_safety.validate_repo_slug(repo)
        if clean_slug in seen_repos:
            return
        seen_repos.add(clean_slug)
        url = hub_safety.repo_slug_to_url(clean_slug)
        dest = hub_safety.resolve_safe_path(ws_root, rel_path)
        cmd = hub_safety.build_clone_command(url=url, dest=dest, branch=branch, depth=depth)
        is_priv = hub_safety.is_private_repo_slug(clean_slug, visibility)
        effective_vis = visibility if not is_priv else (visibility if visibility != "public" else "private")
        entry = {
            "role": role,
            "repo": clean_slug,
            "visibility": effective_vis,
            "branch": branch,
            "relative_path": rel_path,
            "destination": str(dest),
            "url": url,
            "command": cmd,
        }
        if is_priv and not include_private:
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

    bsp_slug, kernel_slug = device["bsp_repo"], device["kernel_repo"]
    overlay_slug, firmware_slug = device["overlay_repo"], device["firmware_repo"]
    common_slug = device.get("common_repo") or soc.get("common_repo")
    bsp_rel = f"silicon/{bsp_slug.split('/', 1)[1]}"
    kernel_rel = f"silicon/{kernel_slug.split('/', 1)[1]}"
    overlay_rel = f"boards/{overlay_slug.split('/', 1)[1]}"
    firmware_rel = f"firmware/{firmware_slug.split('/', 1)[1]}"

    add_repo(role="silicon:bsp", repo=bsp_slug, rel_path=bsp_rel, visibility=device["bsp_visibility"])
    add_repo(role="silicon:kernel", repo=kernel_slug, rel_path=kernel_rel, visibility=device["kernel_visibility"])
    if common_slug:
        add_repo(role="silicon:common", repo=common_slug, rel_path=f"silicon/{common_slug.split('/', 1)[1]}", visibility="private")
    add_repo(role="device:overlay", repo=overlay_slug, rel_path=overlay_rel, visibility=device["overlay_visibility"])
    add_repo(role="device:firmware", repo=firmware_slug, rel_path=firmware_rel, visibility=device["firmware_visibility"])

    symlinks = _plan_ohos_symlinks(layout, ws_root, device, soc, checkouts, bsp_rel, kernel_rel, overlay_rel)
    plan: dict[str, Any] = {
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
    ext = device.get("external_upstream") or soc.get("external_upstream")
    if ext is not None:
        plan["external_upstream"] = ext
    return plan


def execute_init_plan(
    plan: dict[str, Any],
    runner: Callable[..., Any] = subprocess.run,
) -> list[dict[str, Any]]:
    """Execute a previously validated checkout plan."""
    ws_root = Path(plan["workspace"]).resolve()
    ws_root.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []

    for item in plan["checkouts"]:
        dest = hub_safety.resolve_safe_path(ws_root, item["relative_path"])
        if dest.exists():
            results.append({"repo": item["repo"], "destination": str(dest), "status": "exists"})
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        cmd = hub_safety.build_clone_command(
            url=item["url"],
            dest=dest,
            branch=item["branch"],
            depth=plan.get("depth"),
        )
        proc = runner(cmd, check=False)
        rc = getattr(proc, "returncode", 0)
        if rc != 0:
            raise RuntimeError(f"git clone failed (exit {rc}) for {item['repo']}")
        results.append({"repo": item["repo"], "destination": str(dest), "status": "cloned"})

    for link in plan["symlinks"]:
        link_path = hub_safety.resolve_safe_path(ws_root, link["link_relative"])
        target_path = hub_safety.resolve_safe_path(ws_root, link["target_relative"])
        link_path.parent.mkdir(parents=True, exist_ok=True)
        if link_path.is_symlink() or link_path.exists():
            continue
        rel_target = os.path.relpath(target_path, start=link_path.parent)
        os.symlink(rel_target, link_path)
        results.append({"symlink": link["link_relative"], "target": rel_target, "status": "linked"})

    return results
