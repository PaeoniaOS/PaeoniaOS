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
        if not sibling.is_file():
            self.skipTest("sibling PaeoniaOS/devices catalog not present in single-repo checkout")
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

            # Unbounded external path under symlinked ancestor (e.g. /var -> /private/var) is allowed when target is regular,
            # while bounded root check rejects any symlink ancestor inside root
            real_dir = tmp / "real_dir"
            real_dir.mkdir()
            (real_dir / "devices.json").write_text(json.dumps(_sample_catalog_payload()), encoding="utf-8")
            link_dir = tmp / "link_dir"
            os.symlink(real_dir, link_dir)
            loaded_via_link_dir = hub_catalog.load_devices_json(link_dir / "devices.json")
            self.assertEqual(len(loaded_via_link_dir["device"]), 1)
            with self.assertRaises(hub_safety.ValidationError):
                hub_safety.reject_symlink_path(link_dir / "devices.json", label="bounded", root=tmp)

            bad = tmp / "bad.json"
            bad.write_text("{malformed", encoding="utf-8")
            with self.assertRaises(hub_safety.ValidationError):
                hub_catalog.load_devices_json(bad)

            # Invalid external_upstream URLs / .git & trailing-slash private bypasses / non-dict rejected on both device & soc
            bad_upstreams: list[object] = [
                {"org": "community", "repo": "demo", "url": "http://github.com/community/demo"},
                {"org": "community", "repo": "demo", "url": "https://github.com/ExampleOrg/demo-firmware.git/"},
                {"org": "community", "repo": "demo", "url": "https://github.com/ExampleOrg/demo-overlay.git"},
                {"org": "community", "repo": "demo", "url": "https://github.com/ExampleOrg/demo-private/"},
                {"org": "community", "repo": "demo", "url": "https://github.com/ExampleOrg/demo-dev.git/"},
                {"org": "community", "repo": "demo", "url": "https://github.com/ExampleOrg/qualcomm-common.git/"},
                {"org": "community", "repo": "demo", "url": "https://github.com/ExampleOrg/demo%2dfirmware/"},
                {"org": "community", "repo": "demo-firmware", "url": "https://github.com/community/public-demo"},
                {"org": "community", "repo": "demo", "url": "https://github.com/community/demo", "notes": "bad\x07ctrl"},
                None,
                "not-a-mapping",
            ]
            for idx, bad_item in enumerate(bad_upstreams):
                bad_dev = _sample_catalog_payload()
                bad_dev["devices"][0]["external_upstream"] = bad_item
                bad_dev_path = tmp / f"bad_dev_{idx}.json"
                bad_dev_path.write_text(json.dumps(bad_dev), encoding="utf-8")
                with self.assertRaises(hub_safety.ValidationError, msg=f"device case {idx} should fail"):
                    hub_catalog.load_devices_json(bad_dev_path)

                bad_soc = _sample_catalog_payload()
                bad_soc["socs"][0]["external_upstream"] = bad_item
                bad_soc_path = tmp / f"bad_soc_{idx}.json"
                bad_soc_path.write_text(json.dumps(bad_soc), encoding="utf-8")
                with self.assertRaises(hub_safety.ValidationError, msg=f"soc case {idx} should fail"):
                    hub_catalog.load_devices_json(bad_soc_path)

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

    def test_duplicate_policy_files_removed_and_readme_links_org_ssot(self) -> None:
        for fname in ("CONTRIBUTING.md", "CONTRIBUTING.zh-CN.md", "SECURITY.md", "SECURITY.zh-CN.md"):
            self.assertFalse((REPO_ROOT / fname).exists(), f"Duplicate policy file should be removed: {fname}")
        readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        readme_zh = (REPO_ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.md", readme_en)
        self.assertIn("https://github.com/PaeoniaOS/.github/blob/main/SECURITY.md", readme_en)
        self.assertIn("https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.zh-CN.md", readme_zh)
        self.assertIn("https://github.com/PaeoniaOS/.github/blob/main/SECURITY.zh-CN.md", readme_zh)

    def test_hygiene_subcommand_thin_delegation_and_negative_cases(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            clean_repo = tmp / "sample_repo"
            clean_repo.mkdir()
            (clean_repo / "README.md").write_text("# Sample\n", encoding="utf-8")

            # Missing gate-repo returns exit 1 with offline guidance
            empty_gate = tmp / "missing_gate"
            empty_gate.mkdir()
            res_missing = subprocess.run(
                [str(REPO_ROOT / "paeonia"), "hygiene", "--target", str(clean_repo), "--gate-repo", str(empty_gate), "--no-dco"],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_missing.returncode, 1)
            self.assertIn("PAEONIA_ORG_GITHUB_DIR", res_missing.stderr)

            # Symlink gate script rejected with exit 2
            sym_gate = tmp / "sym_gate"
            (sym_gate / "scripts").mkdir(parents=True)
            dummy_real = tmp / "real_gate.py"
            dummy_real.write_text("print('hi')\n", encoding="utf-8")
            os.symlink(dummy_real, sym_gate / "scripts" / "hygiene_gate.py")
            res_sym = subprocess.run(
                [str(REPO_ROOT / "paeonia"), "hygiene", "--target", str(clean_repo), "--gate-repo", str(sym_gate), "--no-dco"],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_sym.returncode, 2)
            self.assertIn("Symlink hygiene gate script rejected", res_sym.stderr)

            # Real sibling PaeoniaOS/.github delegation passes both via --gate-repo and PAEONIA_ORG_GITHUB_DIR
            sibling_org = REPO_ROOT.parent / ".github"
            if (sibling_org / "scripts" / "hygiene_gate.py").is_file():
                res_ok = subprocess.run(
                    [
                        str(REPO_ROOT / "paeonia"),
                        "hygiene",
                        "--target",
                        str(clean_repo),
                        "--gate-repo",
                        str(sibling_org),
                        "--no-dco",
                        "--json",
                    ],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
                self.assertTrue(json.loads(res_ok.stdout)["ok"])

                env = dict(os.environ)
                env["PAEONIA_ORG_GITHUB_DIR"] = str(sibling_org)
                res_env = subprocess.run(
                    [str(REPO_ROOT / "paeonia"), "hygiene", "--target", str(clean_repo), "--no-dco"],
                    cwd=tmp,
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res_env.returncode, 0, res_env.stderr)
                self.assertIn("PAEONIA_HYGIENE_GATE=PASS", res_env.stdout)

    def test_hygiene_subcommand_symlink_dir_env_fail_closed_and_profile_allowlist(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            clean_repo = tmp / "sample_repo"
            clean_repo.mkdir()
            (clean_repo / "README.md").write_text("# Sample\n", encoding="utf-8")
            empty_gate = tmp / "missing_gate"
            empty_gate.mkdir()

            # Symlink intermediate scripts/ directory escape rejected with exit 2
            outside_scripts = tmp / "outside_scripts"
            outside_scripts.mkdir()
            (outside_scripts / "hygiene_gate.py").write_text("print('escaped')\n", encoding="utf-8")
            sym_dir_gate = tmp / "sym_dir_gate"
            sym_dir_gate.mkdir()
            os.symlink(outside_scripts, sym_dir_gate / "scripts")
            res_sym_dir = subprocess.run(
                [str(REPO_ROOT / "paeonia"), "hygiene", "--target", str(clean_repo), "--gate-repo", str(sym_dir_gate), "--no-dco"],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_sym_dir.returncode, 2)
            self.assertIn("Symlink hygiene gate scripts directory rejected", res_sym_dir.stderr)

            # Invalid explicit PAEONIA_ORG_GITHUB_DIR must fail closed even when sibling .github exists
            for bad_env_val in (str(empty_gate), ""):
                bad_env = dict(os.environ)
                bad_env["PAEONIA_ORG_GITHUB_DIR"] = bad_env_val
                res_bad_env = subprocess.run(
                    [str(REPO_ROOT / "paeonia"), "hygiene", "--target", str(clean_repo), "--no-dco"],
                    cwd=tmp,
                    env=bad_env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res_bad_env.returncode, 1, f"PAEONIA_ORG_GITHUB_DIR={bad_env_val!r} should fail closed")
                self.assertIn("PAEONIA_ORG_GITHUB_DIR", res_bad_env.stderr)

            # Invalid --profile value rejected by CLI allowlist
            res_bad_prof = subprocess.run(
                [str(REPO_ROOT / "paeonia"), "hygiene", "--target", str(clean_repo), "--profile", "bogus", "--no-dco"],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_bad_prof.returncode, 2)
            self.assertIn("invalid choice", res_bad_prof.stderr)


if __name__ == "__main__":
    unittest.main()
