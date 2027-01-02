#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
"""SSOT device catalog loader with offline manifests/devices.toml fallback."""

from __future__ import annotations

import json
import os
import tomllib
from pathlib import Path
from typing import Any

if __package__:
    from . import hub_safety
else:
    import hub_safety  # type: ignore[no-redef]

REPO_ROOT = Path(__file__).resolve().parent.parent
ENV_CATALOG_VAR = "PAEONIA_DEVICES_CATALOG"


def load_components(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    path = hub_safety.reject_symlink_path(
        repo_root / "manifests" / "components.toml", label="components.toml", root=repo_root
    )
    with path.open("rb") as fh:
        return tomllib.load(fh)


def _normalize_soc_entry(raw: Any, idx: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise hub_safety.ValidationError(f"socs[{idx}] must be an object")
    required = ("id", "vendor", "name", "name_zh", "family", "team", "bsp_repo", "bsp_visibility", "kernel_repo", "kernel_visibility")
    for key in required:
        if not isinstance(raw.get(key), str) or not raw[key].strip():
            raise hub_safety.ValidationError(f"socs[{idx}].{key} is required")
    hub_safety.validate_repo_slug(raw["bsp_repo"])
    hub_safety.validate_repo_slug(raw["kernel_repo"])
    entry: dict[str, Any] = {key: raw[key] for key in required}
    if "common_repo" in raw and raw["common_repo"]:
        hub_safety.validate_repo_slug(raw["common_repo"])
        entry["common_repo"] = raw["common_repo"]
    if "external_upstream" in raw:
        entry["external_upstream"] = hub_safety.validate_external_upstream(raw["external_upstream"], f"socs[{idx}]")
    return entry


def _normalize_device_entry(raw: Any, idx: int, soc_ids: set[str]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise hub_safety.ValidationError(f"devices[{idx}] must be an object")
    required = (
        "id", "vendor", "codename", "model", "model_zh", "form_factor", "soc",
        "status_tier", "stage", "stage_zh", "team",
        "bsp_repo", "bsp_visibility", "kernel_repo", "kernel_visibility",
        "overlay_repo", "overlay_visibility", "firmware_repo", "firmware_visibility",
        "notes", "notes_zh",
    )
    for key in required:
        if not isinstance(raw.get(key), str) or not raw[key].strip():
            raise hub_safety.ValidationError(f"devices[{idx}].{key} is required")
    hub_safety.validate_device_id(raw["id"])
    if raw["id"] != f"{raw['vendor']}/{raw['codename']}":
        raise hub_safety.ValidationError(f"devices[{idx}].id mismatch with vendor/codename")
    if raw["soc"] not in soc_ids:
        raise hub_safety.ValidationError(f"devices[{idx}].soc {raw['soc']!r} not found in socs")
    if raw["firmware_visibility"] != "permanent-private":
        raise hub_safety.ValidationError(f"devices[{idx}].firmware_visibility must be 'permanent-private'")
    for rk in ("bsp_repo", "kernel_repo", "overlay_repo", "firmware_repo"):
        hub_safety.validate_repo_slug(raw[rk])
    maintainers = raw.get("maintainers")
    if not isinstance(maintainers, list) or not maintainers or not all(isinstance(m, str) and m.strip() for m in maintainers):
        raise hub_safety.ValidationError(f"devices[{idx}].maintainers must be a non-empty list of strings")

    entry: dict[str, Any] = {key: raw[key] for key in required}
    entry["maintainers"] = list(maintainers)
    if "common_repo" in raw and raw["common_repo"]:
        hub_safety.validate_repo_slug(raw["common_repo"])
        entry["common_repo"] = raw["common_repo"]
    if "external_upstream" in raw:
        entry["external_upstream"] = hub_safety.validate_external_upstream(raw["external_upstream"], f"devices[{idx}]")
    return entry


def load_devices_json(catalog_path: Path, *, root: Path | None = None) -> dict[str, Any]:
    """Load and validate authoritative PaeoniaOS/devices catalog/devices.json."""
    safe = hub_safety.reject_symlink_path(catalog_path, label="devices.json", root=root)
    if not safe.is_file():
        raise hub_safety.ValidationError(f"Device catalog JSON not found: {safe}")
    try:
        raw = json.loads(safe.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise hub_safety.ValidationError(f"Failed to parse device catalog JSON {safe}: {exc}") from exc
    if not isinstance(raw, dict) or raw.get("schema_version") != 1:
        raise hub_safety.ValidationError(f"Invalid catalog schema_version in {safe}")

    raw_socs = raw.get("socs")
    raw_devices = raw.get("devices")
    if not isinstance(raw_socs, list) or not raw_socs:
        raise hub_safety.ValidationError(f"Catalog 'socs' must be a non-empty list in {safe}")
    if not isinstance(raw_devices, list) or not raw_devices:
        raise hub_safety.ValidationError(f"Catalog 'devices' must be a non-empty list in {safe}")

    socs: list[dict[str, Any]] = []
    soc_ids: set[str] = set()
    for idx, item in enumerate(raw_socs):
        norm = _normalize_soc_entry(item, idx)
        if norm["id"] in soc_ids:
            raise hub_safety.ValidationError(f"Duplicate soc id {norm['id']!r} in {safe}")
        soc_ids.add(norm["id"])
        socs.append(norm)

    devices: list[dict[str, Any]] = []
    dev_ids: set[str] = set()
    for idx, item in enumerate(raw_devices):
        norm = _normalize_device_entry(item, idx, soc_ids)
        if norm["id"] in dev_ids:
            raise hub_safety.ValidationError(f"Duplicate device id {norm['id']!r} in {safe}")
        dev_ids.add(norm["id"])
        devices.append(norm)

    return {
        "schema_version": 1,
        "source": f"devices.json:{safe}",
        "soc": socs,
        "device": devices,
    }


def resolve_ssot_catalog_path(
    repo_root: Path = REPO_ROOT,
    catalog_path: Path | None = None,
) -> Path | None:
    """Resolve optional SSOT catalog/devices.json via --catalog, env var, or sibling repo."""
    if catalog_path is not None:
        return catalog_path
    env_val = os.environ.get(ENV_CATALOG_VAR, "").strip()
    if env_val:
        return Path(env_val)
    sibling = repo_root.resolve().parent / "devices" / "catalog" / "devices.json"
    if sibling.exists() or sibling.is_symlink():
        return sibling
    return None


def load_devices(
    repo_root: Path = REPO_ROOT,
    *,
    catalog_path: Path | None = None,
    prefer_ssot: bool = True,
) -> dict[str, Any]:
    """Load device matrix from SSOT devices.json when available, else fallback to manifests/devices.toml."""
    if catalog_path is not None:
        return load_devices_json(catalog_path)
    if prefer_ssot:
        env_val = os.environ.get(ENV_CATALOG_VAR, "").strip()
        if env_val:
            return load_devices_json(Path(env_val))
        sibling = repo_root.resolve().parent / "devices" / "catalog" / "devices.json"
        if sibling.exists() or sibling.is_symlink():
            return load_devices_json(sibling, root=sibling.parents[1])

    toml_path = hub_safety.reject_symlink_path(
        repo_root / "manifests" / "devices.toml", label="devices.toml", root=repo_root
    )
    with toml_path.open("rb") as fh:
        data = tomllib.load(fh)
    data.setdefault("source", f"devices.toml:{toml_path}")
    return data


def find_device(devices_data: dict[str, Any], device_id: str) -> dict[str, Any]:
    clean_id = hub_safety.validate_device_id(device_id)
    for item in devices_data.get("device", []):
        if item.get("id") == clean_id:
            return item
    raise hub_safety.ValidationError(f"Unknown device {clean_id!r}; run './paeonia list-devices'")


def find_soc(devices_data: dict[str, Any], soc_id: str) -> dict[str, Any]:
    for item in devices_data.get("soc", []):
        if item.get("id") == soc_id:
            return item
    raise hub_safety.ValidationError(f"Unknown SoC {soc_id!r} in device catalog")
