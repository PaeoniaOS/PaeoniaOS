#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
"""Deterministic generator for manifests/devices.toml and manifests/default.xml from SSOT devices.json."""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from xml.sax.saxutils import quoteattr

if __package__:
    from . import hub_catalog, hub_safety
else:
    import hub_catalog  # type: ignore[no-redef]
    import hub_safety  # type: ignore[no-redef]


def _toml_str(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _toml_str_list(values: list[str]) -> str:
    return "[" + ", ".join(_toml_str(v) for v in values) + "]"


def _append_external_upstream_toml(lines: list[str], prefix: str, ext: dict[str, Any] | None) -> None:
    if not isinstance(ext, dict):
        return
    clean = hub_safety.validate_external_upstream(ext, prefix)
    lines.append(f"[{prefix}.external_upstream]")
    for key in ("org", "repo", "url", "ref", "notes"):
        if key in clean:
            lines.append(f"{key} = {_toml_str(clean[key])}")


def render_devices_toml(catalog: dict[str, Any]) -> str:
    """Render deterministic manifests/devices.toml from validated catalog data."""
    socs: list[dict[str, Any]] = catalog["soc"]
    devices: list[dict[str, Any]] = catalog["device"]
    lines = [
        "# SPDX-License-Identifier: Apache-2.0",
        f"# PaeoniaOS Multi-SoC & Active Device Matrix ({len(socs)} SoCs / {len(devices)} Confirmed Devices)",
        "# Auto-generated from PaeoniaOS/devices/catalog/devices.json by scripts/sync_manifests.py.",
        "",
        "schema_version = 1",
        "",
        "# ---------------------------------------------------------------------------",
        f"# Active Silicon Platforms ({len(socs)} Chipsets)",
        "# ---------------------------------------------------------------------------",
    ]
    for soc in socs:
        lines.extend([
            "",
            "[[soc]]",
            f"id = {_toml_str(soc['id'])}",
            f"vendor = {_toml_str(soc['vendor'])}",
            f"name = {_toml_str(soc['name'])}",
            f"name_zh = {_toml_str(soc['name_zh'])}",
            f"family = {_toml_str(soc['family'])}",
            f"team = {_toml_str(soc['team'])}",
            f"bsp_repo = {_toml_str(soc['bsp_repo'])}",
            f"bsp_visibility = {_toml_str(soc['bsp_visibility'])}",
            f"kernel_repo = {_toml_str(soc['kernel_repo'])}",
            f"kernel_visibility = {_toml_str(soc['kernel_visibility'])}",
        ])
        if soc.get("common_repo"):
            lines.append(f"common_repo = {_toml_str(soc['common_repo'])}")
        _append_external_upstream_toml(lines, "soc", soc.get("external_upstream"))

    lines.extend([
        "",
        "# ---------------------------------------------------------------------------",
        f"# Confirmed Active Devices ({len(devices)} Devices, 2+2 Repository Layout)",
        "# ---------------------------------------------------------------------------",
    ])
    for dev in devices:
        lines.extend([
            "",
            "[[device]]",
            f"id = {_toml_str(dev['id'])}",
            f"vendor = {_toml_str(dev['vendor'])}",
            f"codename = {_toml_str(dev['codename'])}",
            f"model = {_toml_str(dev['model'])}",
            f"model_zh = {_toml_str(dev['model_zh'])}",
            f"form_factor = {_toml_str(dev['form_factor'])}",
            f"soc = {_toml_str(dev['soc'])}",
            f"status_tier = {_toml_str(dev['status_tier'])}",
            f"stage = {_toml_str(dev['stage'])}",
            f"stage_zh = {_toml_str(dev['stage_zh'])}",
            f"team = {_toml_str(dev['team'])}",
            f"maintainers = {_toml_str_list(dev['maintainers'])}",
            f"bsp_repo = {_toml_str(dev['bsp_repo'])}",
            f"bsp_visibility = {_toml_str(dev['bsp_visibility'])}",
            f"kernel_repo = {_toml_str(dev['kernel_repo'])}",
            f"kernel_visibility = {_toml_str(dev['kernel_visibility'])}",
            f"overlay_repo = {_toml_str(dev['overlay_repo'])}",
            f"overlay_visibility = {_toml_str(dev['overlay_visibility'])}",
            f"firmware_repo = {_toml_str(dev['firmware_repo'])}",
            f"firmware_visibility = {_toml_str(dev['firmware_visibility'])}",
        ])
        if dev.get("common_repo"):
            lines.append(f"common_repo = {_toml_str(dev['common_repo'])}")
        lines.append(f"notes = {_toml_str(dev['notes'])}")
        lines.append(f"notes_zh = {_toml_str(dev['notes_zh'])}")
        _append_external_upstream_toml(lines, "device", dev.get("external_upstream"))

    output = "\n".join(lines) + "\n"
    if any(ch in output for ch in hub_safety.MIDDLE_DOTS):
        raise hub_safety.ValidationError("Rendered devices.toml contains forbidden middle dot")
    tomllib.loads(output)
    return output


def _xml_project_line(name: str, path: str, groups: str, remote: str | None = None) -> str:
    remote_part = f" remote={quoteattr(remote)}" if remote else ""
    return f"  <project name={quoteattr(name)} path={quoteattr(path)}{remote_part} groups={quoteattr(groups)} />"


def render_default_xml(catalog: dict[str, Any], components_data: dict[str, Any]) -> str:
    """Render deterministic public-only Google repo manifest manifests/default.xml."""
    components = components_data.get("component", [])
    core_comps = [c for c in components if c.get("default_sync") and c.get("layer") not in ("kernel-pool", "graphics-pool")]
    pool_comps = [c for c in components if c.get("layer") in ("kernel-pool", "graphics-pool")]
    opt_comps = [c for c in components if not c.get("default_sync")]

    def _comp_group(comp: dict[str, Any]) -> str:
        prefix = "default" if comp.get("default_sync") else "optional"
        layer = comp.get("layer", "core")
        group_name = "core" if layer == "runtime" else ("docs" if layer == "documentation" else layer)
        return f"{prefix},{group_name}"

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- SPDX-License-Identifier: Apache-2.0 -->",
        "<!-- PaeoniaOS Public Workspace Manifest (Google git-repo compatible) -->",
        "<!-- Auto-generated from PaeoniaOS/devices/catalog/devices.json + manifests/components.toml -->",
        "<manifest>",
        '  <remote name="paeoniaos" fetch="https://github.com/PaeoniaOS/" />',
        '  <remote name="paeoniaos-devices" fetch="https://github.com/PaeoniaOS-Devices/" />',
        "",
        '  <default remote="paeoniaos" revision="main" sync-j="4" />',
        "",
        "  <!-- Core Runtime, Tooling & Verification -->",
    ]
    for comp in core_comps:
        if comp.get("visibility") != "public":
            continue
        lines.append(_xml_project_line(comp["id"], comp["path"], _comp_group(comp)))

    lines.extend(["", "  <!-- Cross-Silicon Shared Driver & Graphics Reuse Pools -->"])
    for comp in pool_comps:
        if comp.get("visibility") != "public":
            continue
        lines.append(_xml_project_line(comp["id"], comp["path"], _comp_group(comp)))

    lines.extend(["", "  <!-- Optional Plugins & Bilingual Documentation Portal -->"])
    for comp in opt_comps:
        if comp.get("visibility") != "public":
            continue
        lines.append(_xml_project_line(comp["id"], comp["path"], _comp_group(comp)))

    lines.extend(["", "  <!-- Public Silicon BSP & Kernel Repositories (PaeoniaOS-Devices) -->"])
    seen_silicon: set[str] = set()
    for soc in catalog["soc"]:
        for repo_key, vis_key in (("bsp_repo", "bsp_visibility"), ("kernel_repo", "kernel_visibility")):
            slug = soc[repo_key]
            vis = soc[vis_key]
            if hub_safety.is_private_repo_slug(slug, vis):
                continue
            repo_name = slug.split("/", 1)[1]
            if repo_name in seen_silicon:
                continue
            seen_silicon.add(repo_name)
            group_tag = soc["family"] if soc["family"].startswith(soc["vendor"]) else f"{soc['vendor']}-{soc['family']}"
            lines.append(
                _xml_project_line(
                    repo_name,
                    f"silicon/{repo_name}",
                    f"default,silicon,{group_tag}",
                    remote="paeoniaos-devices",
                )
            )
    lines.append("</manifest>")
    output = "\n".join(lines) + "\n"
    ET.fromstring(output)
    return output


def sync_or_check_manifests(
    catalog_path: Path,
    repo_root: Path = hub_catalog.REPO_ROOT,
    *,
    check: bool = False,
) -> list[str]:
    """Generate or drift-check manifests/devices.toml and manifests/default.xml."""
    catalog = hub_catalog.load_devices_json(catalog_path)
    components = hub_catalog.load_components(repo_root)
    targets = (
        (repo_root / "manifests" / "devices.toml", render_devices_toml(catalog)),
        (repo_root / "manifests" / "default.xml", render_default_xml(catalog, components)),
    )
    issues: list[str] = []
    for target, expected in targets:
        safe = hub_safety.reject_symlink_path(target, label=target.name, root=repo_root)
        if check:
            if not safe.is_file():
                issues.append(f"missing_manifest:{safe.name}")
                continue
            if safe.read_text(encoding="utf-8") != expected:
                issues.append(f"manifest_drift:{safe.name}")
        else:
            hub_safety.atomic_write_text(safe, expected, root=repo_root)
    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sync or check manifests/{devices.toml,default.xml} from SSOT devices.json")
    ap.add_argument("--catalog", type=Path, default=None, help="Path to PaeoniaOS/devices catalog/devices.json")
    ap.add_argument("--repo-root", type=Path, default=hub_catalog.REPO_ROOT, help="PaeoniaOS flagship repo root")
    ap.add_argument("--check", action="store_true", help="Fail if generated manifests differ from files on disk")
    args = ap.parse_args(argv)

    repo_root = args.repo_root.resolve()
    cat_path = hub_catalog.resolve_ssot_catalog_path(repo_root, args.catalog)
    if cat_path is None:
        print("FAIL: no SSOT devices.json found (pass --catalog or set PAEONIA_DEVICES_CATALOG)", file=sys.stderr)
        return 1
    try:
        issues = sync_or_check_manifests(cat_path, repo_root, check=args.check)
    except hub_safety.ValidationError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if issues:
        for item in issues:
            print(f"FAIL: {item}", file=sys.stderr)
        return 1
    mode = "CHECK_PASS" if args.check else "SYNC_PASS"
    print(f"PAEONIA_MANIFESTS_{mode}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
