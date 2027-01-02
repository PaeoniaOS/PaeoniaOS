#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
"""SSOT sync, drift detection, symlink defense, and external_upstream tests for PaeoniaOS hub."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import hub_catalog, hub_planner, hub_safety, sync_manifests

REPO_ROOT = Path(__file__).resolve().parents[1]


def _sample_catalog_payload() -> dict:
    return {
        "schema_version": 1,
        "socs": [
            {
                "id": "demo-soc1",
                "vendor": "demo",
                "label": "DEMO1",
                "name": "Demo SoC 1",
                "name_zh": "示例芯片 1",
                "family": "demo-soc1",
                "ws_family": "demo-soc1",
                "ohos_soc_name": "soc1",
                "team": "PaeoniaOS-Devices/team-demo-soc1",
                "bsp_repo": "PaeoniaOS-Devices/demo-soc1-bsp",
                "bsp_visibility": "public",
                "kernel_repo": "PaeoniaOS-Devices/demo-soc1-kernel",
                "kernel_visibility": "public",
            }
        ],
        "devices": [
            {
                "id": "demo/board1",
                "vendor": "demo",
                "codename": "board1",
                "model": "Demo Board 1",
                "model_zh": "示例开发板 1",
                "form_factor": "sbc",
                "soc": "demo-soc1",
                "status_tier": "stage3",
                "stage": "Stage 3 (Verified)",
                "stage_zh": "Stage 3（已验证）",
                "team": "PaeoniaOS-Devices/team-demo-soc1",
                "maintainers": ["demo-dev"],
                "bsp_repo": "PaeoniaOS-Devices/demo-soc1-bsp",
                "bsp_visibility": "public",
                "kernel_repo": "PaeoniaOS-Devices/demo-soc1-kernel",
                "kernel_visibility": "public",
                "overlay_repo": "PaeoniaOS-Devices/demo-board1-overlay",
                "overlay_visibility": "private",
                "firmware_repo": "PaeoniaOS-Devices/demo-board1-firmware",
                "firmware_visibility": "permanent-private",
                "notes": "Demo device note.",
                "notes_zh": "示例设备说明。",
                "external_upstream": {
                    "org": "community-port",
                    "repo": "demo-board1-ohos",
                    "url": "https://github.com/community-port/demo-board1-ohos",
                    "ref": "main",
                    "notes": "Community mirror",
                },
            }
        ],
    }


class TestHubSSOTAndSync(unittest.TestCase):
    def test_duplicate_ecosystem_map_svg_removed(self) -> None:
        self.assertFalse((REPO_ROOT / "assets" / "ecosystem-map.svg").exists())

    def test_sync_manifests_zero_drift_against_sibling_ssot(self) -> None:
        sibling = REPO_ROOT.parent / "devices" / "catalog" / "devices.json"
        if sibling.is_file():
            issues = sync_manifests.sync_or_check_manifests(sibling, REPO_ROOT, check=True)
            self.assertEqual(issues, [])

    def test_sync_manifests_write_check_and_drift_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            work_repo = tmp / "hub"
            shutil.copytree(REPO_ROOT / "manifests", work_repo / "manifests")
            cat_file = tmp / "devices.json"
            cat_file.write_text(json.dumps(_sample_catalog_payload()), encoding="utf-8")

            # Sync manifests from custom catalog -> zero drift
            self.assertEqual(sync_manifests.sync_or_check_manifests(cat_file, work_repo, check=False), [])
            self.assertEqual(sync_manifests.sync_or_check_manifests(cat_file, work_repo, check=True), [])

            # Generated default.xml has public silicon repo and no private repos
            xml_txt = (work_repo / "manifests" / "default.xml").read_text(encoding="utf-8")
            self.assertIn("demo-soc1-bsp", xml_txt)
            self.assertNotIn("demo-board1-firmware", xml_txt)

            # Mutate devices.toml -> drift caught
            (work_repo / "manifests" / "devices.toml").write_text("schema_version = 1\n", encoding="utf-8")
            drift = sync_manifests.sync_or_check_manifests(cat_file, work_repo, check=True)
            self.assertEqual(drift, ["manifest_drift:devices.toml"])

    def test_negative_symlink_malformed_and_atomic_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            real = tmp / "devices.json"
            real.write_text(json.dumps(_sample_catalog_payload()), encoding="utf-8")

            link = tmp / "link.json"
            os.symlink(real, link)
            with self.assertRaises(hub_safety.ValidationError):
                hub_catalog.load_devices_json(link)

            bad = tmp / "bad.json"
            bad.write_text("{malformed", encoding="utf-8")
            with self.assertRaises(hub_safety.ValidationError):
                hub_catalog.load_devices_json(bad)

            # Invalid external_upstream URL rejected
            bad_ext = _sample_catalog_payload()
            bad_ext["devices"][0]["external_upstream"]["url"] = "http://github.com/community/demo"
            bad_ext_path = tmp / "bad_ext.json"
            bad_ext_path.write_text(json.dumps(bad_ext), encoding="utf-8")
            with self.assertRaises(hub_safety.ValidationError):
                hub_catalog.load_devices_json(bad_ext_path)

            # Atomic rollback preserves original target file
            target = tmp / "devices.toml"
            target.write_text("ORIGINAL = true\n", encoding="utf-8")

            def _boom(_tmp_path: Path) -> None:
                raise OSError("simulated atomic write failure")

            with self.assertRaises(OSError):
                hub_safety.atomic_write_text(target, "CORRUPTED = true\n", before_replace_hook=_boom)
            self.assertEqual(target.read_text(encoding="utf-8"), "ORIGINAL = true\n")
            self.assertEqual([p for p in tmp.iterdir() if p.name.endswith(".tmp")], [])

    def test_external_upstream_and_cli_from_external_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            cat_file = tmp / "devices.json"
            cat_file.write_text(json.dumps(_sample_catalog_payload()), encoding="utf-8")

            # Run ./paeonia from external cwd to verify zero sys.path mutation and launcher portability
            res_show = subprocess.run(
                [str(REPO_ROOT / "paeonia"), "show", "demo/board1", "--catalog", str(cat_file)],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_show.returncode, 0, res_show.stderr)
            self.assertIn("https://github.com/community-port/demo-board1-ohos", res_show.stdout)

            res_init = subprocess.run(
                [
                    str(REPO_ROOT / "paeonia"),
                    "init",
                    "--device",
                    "demo/board1",
                    "--catalog",
                    str(cat_file),
                    "--workspace",
                    str(tmp / "ws"),
                    "--dry-run",
                    "--json",
                ],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_init.returncode, 0, res_init.stderr)
            payload = json.loads(res_init.stdout)
            self.assertEqual(
                payload["plan"]["external_upstream"]["url"],
                "https://github.com/community-port/demo-board1-ohos",
            )

            # Offline fallback when sibling does not exist
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop(hub_catalog.ENV_CATALOG_VAR, None)
                offline = hub_catalog.load_devices(REPO_ROOT, prefer_ssot=False)
                self.assertTrue(offline["source"].startswith("devices.toml:"))
                self.assertEqual(len(offline["device"]), 15)


if __name__ == "__main__":
    unittest.main()
