# SPDX-License-Identifier: Apache-2.0
"""Unit and compliance tests for PaeoniaOS/PaeoniaOS manifests and ./paeonia CLI."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import paeonia_hub  # noqa: E402

EXPECTED_CORE_COMPONENTS = {
    "core",
    "builder",
    "gki-sdk",
    "recovery",
    "ohos-kernel-drivers",
    "mesa-ohos",
    "devices",
    "plugin",
    "docs",
}

EXPECTED_SOC_IDS = {
    "xiaomi-xring-o1",
    "hisilicon-kirin9000c",
    "qualcomm-sm8850",
    "qualcomm-sm8750",
    "qualcomm-sm8550",
    "qualcomm-sm8250",
    "qualcomm-sdm660",
    "mediatek-mt6891",
    "mediatek-mt6855",
    "mediatek-mt5895",
    "apple-a9",
}

EXPECTED_DEVICE_IDS = {
    "xiaomi/dijun",
    "xiaomi/jinghu",
    "xiaomi/violin",
    "huawei/qingyun-l420x",
    "apple/snowcastle",
    "oneplus/opd2513",
    "honor/aap-an00",
    "xiaomi/dada",
    "xiaomi/sheng",
    "huawei/dby-w09",
    "xiaomi/elish",
    "oppo/r11s",
    "xiaomi/chopin",
    "motorola/cancunf",
    "xiaomi/tschick",
}


class ManifestIntegrityTests(unittest.TestCase):
    def test_components_toml_catalog(self) -> None:
        data = paeonia_hub.load_components(REPO_ROOT)
        self.assertEqual(data.get("schema_version"), 1)
        components = data.get("component", [])
        ids = [c["id"] for c in components]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate component IDs found")
        self.assertEqual(set(ids), EXPECTED_CORE_COMPONENTS)

        paths = [c["path"] for c in components]
        self.assertEqual(len(paths), len(set(paths)), "Duplicate checkout paths found")

        for comp in components:
            for field in (
                "id",
                "repo",
                "url",
                "default_branch",
                "path",
                "layer",
                "license",
                "visibility",
                "role",
                "role_zh",
            ):
                self.assertTrue(comp.get(field), f"Missing {field} in component {comp.get('id')}")
            paeonia_hub.validate_repo_slug(comp["repo"])
            paeonia_hub.validate_repo_url(comp["url"])
            paeonia_hub.validate_branch(comp["default_branch"])
            self.assertEqual(comp["visibility"], "public")

        pools = data.get("shared_pool", [])
        pool_ids = {p["id"] for p in pools}
        self.assertEqual(pool_ids, {"ohos-kernel-drivers", "mesa-ohos", "qualcomm-common"})

    def test_devices_toml_matrix_and_naming(self) -> None:
        data = paeonia_hub.load_devices(REPO_ROOT)
        self.assertEqual(data.get("schema_version"), 1)

        socs = data.get("soc", [])
        soc_ids = [s["id"] for s in socs]
        self.assertEqual(len(soc_ids), 11)
        self.assertEqual(len(soc_ids), len(set(soc_ids)))
        self.assertEqual(set(soc_ids), EXPECTED_SOC_IDS)

        devices = data.get("device", [])
        dev_ids = [d["id"] for d in devices]
        self.assertEqual(len(dev_ids), 15)
        self.assertEqual(len(dev_ids), len(set(dev_ids)))
        self.assertEqual(set(dev_ids), EXPECTED_DEVICE_IDS)

        required_fields = (
            "id",
            "vendor",
            "codename",
            "model",
            "model_zh",
            "form_factor",
            "soc",
            "status_tier",
            "stage",
            "stage_zh",
            "team",
            "maintainers",
            "bsp_repo",
            "bsp_visibility",
            "kernel_repo",
            "kernel_visibility",
            "overlay_repo",
            "overlay_visibility",
            "firmware_repo",
            "firmware_visibility",
            "notes",
            "notes_zh",
        )
        for dev in devices:
            for field in required_fields:
                self.assertTrue(dev.get(field), f"Missing {field} in device {dev.get('id')}")
            paeonia_hub.validate_device_id(dev["id"])
            self.assertEqual(dev["id"], f"{dev['vendor']}/{dev['codename']}")
            self.assertIn(dev["soc"], EXPECTED_SOC_IDS)
            self.assertIn(dev["form_factor"], {"phone", "tablet", "laptop", "sbc", "tv"})
            self.assertIn(dev["status_tier"], {"stage3", "stage1-2", "incubating"})
            self.assertTrue(dev["team"].startswith("PaeoniaOS-Devices/team-"))

            for key in ("bsp_repo", "kernel_repo", "overlay_repo", "firmware_repo"):
                paeonia_hub.validate_repo_slug(dev[key])
            self.assertTrue(dev["bsp_repo"].endswith("-bsp"))
            self.assertTrue(dev["kernel_repo"].endswith("-kernel"))
            self.assertTrue(dev["overlay_repo"].endswith("-overlay"))
            self.assertTrue(dev["firmware_repo"].endswith("-firmware"))
            self.assertEqual(
                dev["firmware_visibility"],
                "permanent-private",
                f"Firmware repo for {dev['id']} must stay permanent-private",
            )

        l420x = paeonia_hub.find_device(data, "huawei/qingyun-l420x")
        self.assertEqual(l420x["model"], "Huawei Qingyun L420x")
        self.assertEqual(l420x["model_zh"], "华为擎云 L420x")
        self.assertEqual(l420x["soc"], "hisilicon-kirin9000c")

        elish = paeonia_hub.find_device(data, "xiaomi/elish")
        self.assertEqual(elish["soc"], "qualcomm-sm8250")
        self.assertEqual(elish["bsp_repo"], "PaeoniaOS-Devices/qualcomm-sm8250-bsp")
        self.assertEqual(elish["kernel_repo"], "PaeoniaOS-Devices/qualcomm-sm8250-kernel")
        self.assertNotIn("sm8250-ac", elish["bsp_repo"])
        self.assertNotIn("sm8250-ac", elish["kernel_repo"])

    def test_default_xml_valid_and_public_only(self) -> None:
        xml_path = REPO_ROOT / "manifests" / "default.xml"
        tree = ET.parse(xml_path)
        root = tree.getroot()
        self.assertEqual(root.tag, "manifest")

        remotes = {el.attrib["name"]: el.attrib["fetch"] for el in root.findall("remote")}
        self.assertEqual(remotes.get("paeoniaos"), "https://github.com/PaeoniaOS/")
        self.assertEqual(remotes.get("paeoniaos-devices"), "https://github.com/PaeoniaOS-Devices/")

        default_el = root.find("default")
        self.assertIsNotNone(default_el)
        assert default_el is not None
        self.assertEqual(default_el.attrib.get("remote"), "paeoniaos")
        self.assertEqual(default_el.attrib.get("revision"), "main")

        projects = root.findall("project")
        self.assertGreaterEqual(len(projects), 13)
        seen_paths: set[str] = set()
        project_names: set[str] = set()
        for proj in projects:
            name = proj.attrib["name"]
            path = proj.attrib["path"]
            self.assertNotIn(path, seen_paths, f"Duplicate project path in default.xml: {path}")
            seen_paths.add(path)
            project_names.add(name)
            self.assertFalse(
                name.endswith(("-firmware", "-dev", "-private", "-overlay")),
                f"Private-only repo must not appear in public default.xml: {name}",
            )

        self.assertTrue(EXPECTED_CORE_COMPONENTS.issubset(project_names))
        for pub_silicon in (
            "xiaomi-xring-o1-bsp",
            "xiaomi-xring-o1-kernel",
            "hisilicon-charlotte-bsp",
            "hisilicon-charlotte-kernel",
        ):
            self.assertIn(pub_silicon, project_names)


class CliAndSecurityTests(unittest.TestCase):
    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(REPO_ROOT / "paeonia"), *args],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cli_subcommands_end_to_end(self) -> None:
        res_comp = self._run_cli("list-components", "--json")
        self.assertEqual(res_comp.returncode, 0, res_comp.stderr)
        comp_payload = json.loads(res_comp.stdout)
        self.assertEqual(len(comp_payload["component"]), 9)

        res_dev = self._run_cli("list-devices", "--json")
        self.assertEqual(res_dev.returncode, 0, res_dev.stderr)
        dev_payload = json.loads(res_dev.stdout)
        self.assertEqual(len(dev_payload["socs"]), 11)
        self.assertEqual(len(dev_payload["devices"]), 15)

        res_chopin = self._run_cli("show", "xiaomi/chopin")
        self.assertEqual(res_chopin.returncode, 0, res_chopin.stderr)
        self.assertIn("Redmi Note 10 Pro 5G", res_chopin.stdout)
        self.assertIn("PaeoniaOS-Devices/mediatek-mt6891-bsp", res_chopin.stdout)
        self.assertIn("PaeoniaOS-Devices/mediatek-mt6891-kernel", res_chopin.stdout)
        self.assertIn("PaeoniaOS-Devices/xiaomi-chopin-overlay", res_chopin.stdout)
        self.assertIn("PaeoniaOS-Devices/xiaomi-chopin-firmware", res_chopin.stdout)

        res_dada = self._run_cli("show", "xiaomi/dada")
        self.assertEqual(res_dada.returncode, 0, res_dada.stderr)
        self.assertIn("Xiaomi 15", res_dada.stdout)
        self.assertIn("PaeoniaOS-Devices/qualcomm-sm8750-bsp", res_dada.stdout)
        self.assertIn("PaeoniaOS-Devices/qualcomm-common", res_dada.stdout)
        self.assertIn("PaeoniaOS-Devices/xiaomi-dada-firmware", res_dada.stdout)

        res_show = self._run_cli("show", "huawei/qingyun-l420x")
        self.assertEqual(res_show.returncode, 0, res_show.stderr)
        self.assertIn("Huawei Qingyun L420x", res_show.stdout)
        self.assertIn("华为擎云 L420x", res_show.stdout)

        res_tv = self._run_cli("show", "xiaomi/tschick")
        self.assertEqual(res_tv.returncode, 0, res_tv.stderr)
        self.assertIn("Xiaomi Mi TV Master 77 OLED (L77M7-Z1)", res_tv.stdout)
        self.assertIn("PaeoniaOS-Devices/mediatek-mt5895-bsp", res_tv.stdout)
        self.assertIn("PaeoniaOS-Devices/xiaomi-tschick-firmware", res_tv.stdout)

        with tempfile.TemporaryDirectory() as tmpdir:
            res_init = self._run_cli(
                "init",
                "--device",
                "xiaomi/dijun",
                "--workspace",
                tmpdir,
                "--layout",
                "ohos-symlink",
                "--dry-run",
                "--json",
            )
            self.assertEqual(res_init.returncode, 0, res_init.stderr)
            payload = json.loads(res_init.stdout)
            self.assertEqual(payload["mode"], "dry-run")
            plan = payload["plan"]
            self.assertEqual(plan["device"], "xiaomi/dijun")
            self.assertEqual(plan["layout"], "ohos-symlink")
            self.assertGreaterEqual(len(plan["checkouts"]), 9)
            self.assertEqual(len(plan["skipped_private"]), 2)
            self.assertGreaterEqual(len(plan["symlinks"]), 4)
            for item in plan["checkouts"]:
                cmd = item["command"]
                self.assertIn("--", cmd)
                sep_idx = cmd.index("--")
                self.assertEqual(cmd[sep_idx + 1], item["url"])
                self.assertEqual(cmd[sep_idx + 2], item["destination"])

    def test_init_qualcomm_private_skips_private_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            plan_public = paeonia_hub.build_init_plan(
                REPO_ROOT, "oneplus/opd2513", Path(tmpdir), include_private=False
            )
            skipped_repos = {i["repo"] for i in plan_public["skipped_private"]}
            self.assertIn("PaeoniaOS-Devices/qualcomm-sm8850-bsp", skipped_repos)
            self.assertIn("PaeoniaOS-Devices/qualcomm-sm8850-kernel", skipped_repos)
            self.assertIn("PaeoniaOS-Devices/qualcomm-common", skipped_repos)
            self.assertIn("PaeoniaOS-Devices/oneplus-opd2513-overlay", skipped_repos)
            self.assertIn("PaeoniaOS-Devices/oneplus-opd2513-firmware", skipped_repos)

            plan_all = paeonia_hub.build_init_plan(
                REPO_ROOT, "oneplus/opd2513", Path(tmpdir), include_private=True
            )
            self.assertEqual(plan_all["skipped_private"], [])
            checked_repos = {i["repo"] for i in plan_all["checkouts"]}
            self.assertIn("PaeoniaOS-Devices/qualcomm-common", checked_repos)

            plan_dada_pub = paeonia_hub.build_init_plan(
                REPO_ROOT, "xiaomi/dada", Path(tmpdir), include_private=False
            )
            dada_skipped = {i["repo"] for i in plan_dada_pub["skipped_private"]}
            self.assertEqual(
                dada_skipped,
                {
                    "PaeoniaOS-Devices/qualcomm-sm8750-bsp",
                    "PaeoniaOS-Devices/qualcomm-sm8750-kernel",
                    "PaeoniaOS-Devices/qualcomm-common",
                    "PaeoniaOS-Devices/xiaomi-dada-overlay",
                    "PaeoniaOS-Devices/xiaomi-dada-firmware",
                },
            )
            plan_dada_all = paeonia_hub.build_init_plan(
                REPO_ROOT, "xiaomi/dada", Path(tmpdir), include_private=True
            )
            self.assertEqual(plan_dada_all["skipped_private"], [])
            dada_checked = {i["repo"] for i in plan_dada_all["checkouts"]}
            self.assertIn("PaeoniaOS-Devices/qualcomm-sm8750-bsp", dada_checked)
            self.assertIn("PaeoniaOS-Devices/qualcomm-common", dada_checked)
            self.assertIn("PaeoniaOS-Devices/xiaomi-dada-overlay", dada_checked)

            plan_chopin_pub = paeonia_hub.build_init_plan(
                REPO_ROOT, "xiaomi/chopin", Path(tmpdir), include_private=False
            )
            chopin_skipped = {i["repo"] for i in plan_chopin_pub["skipped_private"]}
            self.assertEqual(
                chopin_skipped,
                {
                    "PaeoniaOS-Devices/mediatek-mt6891-bsp",
                    "PaeoniaOS-Devices/mediatek-mt6891-kernel",
                    "PaeoniaOS-Devices/xiaomi-chopin-overlay",
                    "PaeoniaOS-Devices/xiaomi-chopin-firmware",
                },
            )
            plan_chopin_all = paeonia_hub.build_init_plan(
                REPO_ROOT, "xiaomi/chopin", Path(tmpdir), include_private=True
            )
            self.assertEqual(plan_chopin_all["skipped_private"], [])
            chopin_checked = {i["repo"] for i in plan_chopin_all["checkouts"]}
            self.assertIn("PaeoniaOS-Devices/mediatek-mt6891-bsp", chopin_checked)
            self.assertIn("PaeoniaOS-Devices/mediatek-mt6891-kernel", chopin_checked)
            self.assertIn("PaeoniaOS-Devices/xiaomi-chopin-overlay", chopin_checked)

            plan_tv_pub = paeonia_hub.build_init_plan(
                REPO_ROOT, "xiaomi/tschick", Path(tmpdir), include_private=False
            )
            tv_skipped = {i["repo"] for i in plan_tv_pub["skipped_private"]}
            self.assertEqual(
                tv_skipped,
                {
                    "PaeoniaOS-Devices/mediatek-mt5895-bsp",
                    "PaeoniaOS-Devices/mediatek-mt5895-kernel",
                    "PaeoniaOS-Devices/xiaomi-tschick-overlay",
                    "PaeoniaOS-Devices/xiaomi-tschick-firmware",
                },
            )
            plan_tv_all = paeonia_hub.build_init_plan(
                REPO_ROOT, "xiaomi/tschick", Path(tmpdir), include_private=True
            )
            self.assertEqual(plan_tv_all["skipped_private"], [])
            tv_checked = {i["repo"] for i in plan_tv_all["checkouts"]}
            self.assertIn("PaeoniaOS-Devices/mediatek-mt5895-kernel", tv_checked)
            self.assertIn("PaeoniaOS-Devices/xiaomi-tschick-overlay", tv_checked)

    def test_all_devices_default_init_never_clones_private_repos(self) -> None:
        data = paeonia_hub.load_devices(REPO_ROOT)
        with tempfile.TemporaryDirectory() as tmpdir:
            for dev in data["device"]:
                plan = paeonia_hub.build_init_plan(
                    REPO_ROOT, dev["id"], Path(tmpdir), include_private=False
                )
                for item in plan["checkouts"]:
                    self.assertEqual(
                        item["visibility"],
                        "public",
                        f"Default init leaked private repo {item['repo']} for {dev['id']}",
                    )
                    self.assertFalse(
                        paeonia_hub.is_private_repo_slug(item["repo"], item["visibility"]),
                        f"Default init leaked private-only slug {item['repo']} for {dev['id']}",
                    )

    def test_check_deps_cli_and_missing_required(self) -> None:
        res_deps = self._run_cli("check-deps", "--json")
        self.assertEqual(res_deps.returncode, 0, res_deps.stderr)
        payload = json.loads(res_deps.stdout)
        self.assertTrue(payload["ok"])
        tools = {item["tool"]: item for item in payload["dependencies"]}
        self.assertTrue(tools["git"]["present"])
        self.assertTrue(tools["python3"]["present"])

        missing = paeonia_hub.check_host_dependencies(which_fn=lambda _: None)
        self.assertFalse(missing["ok"])
        self.assertEqual(set(missing["missing_required"]), {"git", "python3"})

    def test_execute_init_plan_with_mock_runner(self) -> None:
        calls: list[list[str]] = []

        def fake_runner(cmd: list[str], check: bool = False) -> subprocess.CompletedProcess[str]:
            calls.append(cmd)
            dest = Path(cmd[-1])
            dest.mkdir(parents=True, exist_ok=True)
            return subprocess.CompletedProcess(cmd, 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            ws = Path(tmpdir) / "ws"
            plan = paeonia_hub.build_init_plan(
                REPO_ROOT,
                "xiaomi/dijun",
                ws,
                layout="ohos-symlink",
                include_private=False,
                depth=1,
            )
            results = paeonia_hub.execute_init_plan(plan, runner=fake_runner)
            self.assertEqual(len(calls), len(plan["checkouts"]))
            for cmd in calls:
                self.assertIn("--depth", cmd)
                self.assertIn("--", cmd)
            linked = [r for r in results if r["status"] == "linked"]
            self.assertEqual(len(linked), len(plan["symlinks"]))
            for link in plan["symlinks"]:
                lp = Path(link["link_path"])
                self.assertTrue(lp.is_symlink())
                self.assertTrue(lp.resolve().is_relative_to(ws.resolve()))

            # Re-running skips already-cloned directories
            calls.clear()
            results2 = paeonia_hub.execute_init_plan(plan, runner=fake_runner)
            self.assertEqual(calls, [])
            self.assertTrue(all(r["status"] == "exists" for r in results2))

    def test_path_traversal_and_argument_injection_blocked(self) -> None:
        bad_devices = [
            "../etc/passwd",
            "../../shadow",
            "/etc/passwd",
            "--upload-pack=evil",
            "xiaomi/../../escape",
            "xiaomi/-flag",
            "xiaomi\\dijun",
            "",
        ]
        for bad in bad_devices:
            with self.assertRaises(paeonia_hub.ValidationError, msg=f"Should reject {bad!r}"):
                paeonia_hub.validate_device_id(bad)

        bad_urls = [
            "--upload-pack=touch /tmp/pwn",
            "-oProxyCommand=id",
            "ext::sh -c id",
            "file:///etc/passwd",
            "https://evil.example.com/PaeoniaOS/core.git",
            "https://github.com/PaeoniaOS/../other.git",
        ]
        for bad in bad_urls:
            with self.assertRaises(paeonia_hub.ValidationError, msg=f"Should reject {bad!r}"):
                paeonia_hub.validate_repo_url(bad)

        bad_branches = [
            "--upload-pack=evil",
            "-main",
            "main..evil",
            "branch/",
            "a//b",
            "",
        ]
        for bad in bad_branches:
            with self.assertRaises(paeonia_hub.ValidationError, msg=f"Should reject {bad!r}"):
                paeonia_hub.validate_branch(bad)

        with tempfile.TemporaryDirectory() as tmpdir:
            ws = Path(tmpdir) / "workspace"
            outside = Path(tmpdir) / "outside"
            ws.mkdir()
            outside.mkdir()
            escape_link = ws / "escape_dir"
            os.symlink(outside, escape_link)

            for bad_rel in (
                "../outside",
                "a/../../outside",
                "/etc/passwd",
                "-flag",
                ".",
                "escape_dir/sub",
            ):
                with self.assertRaises(
                    paeonia_hub.ValidationError, msg=f"Should reject path {bad_rel!r}"
                ):
                    paeonia_hub.resolve_safe_path(ws, bad_rel)

        # CLI must return exit code 2 for injection payloads
        res_bad = self._run_cli("init", "--device", "../../etc/passwd", "--dry-run")
        self.assertEqual(res_bad.returncode, 2)


class PublicComplianceRegressionTests(unittest.TestCase):
    def test_zero_forbidden_terms_middle_dots_or_binaries(self) -> None:
        forbidden_exts = (
            ".png",
            ".jpg",
            ".jpeg",
            ".webp",
            ".ttf",
            ".otf",
            ".sdf",
            ".so",
            ".ko",
            ".img",
            ".bin",
            ".fw",
            ".dtb",
            ".dtbo",
            ".pyc",
        )
        # Constructed piecewise to avoid false positives in upstream hygiene scanners.
        forbidden_tokens = [
            ("\u00b7", "middle_dot_u00b7"),
            ("\u30fb", "katakana_middle_dot_u30fb"),
            ("t." + "me/", "telegram_link"),
            ("unio" + "deck", "archived_uniodeck"),
            ("uni" + "su", "archived_unisu"),
        ]
        internal_build_re = re.compile(r"\b(?:b0000\d+|sp1\d|6\.0\.0\.130)\b", re.IGNORECASE)

        for dp, dn, fn in os.walk(REPO_ROOT):
            dn[:] = [d for d in dn if d not in (".git", "__pycache__", ".venv", "workspace")]
            for name in fn:
                fp = Path(dp) / name
                rel = fp.relative_to(REPO_ROOT).as_posix()
                self.assertFalse(
                    name.lower().endswith(forbidden_exts),
                    f"Forbidden binary/font/raster asset in flagship repo: {rel}",
                )
                raw = fp.read_bytes()
                self.assertNotIn(b"\x00", raw, f"NUL binary byte found in {rel}")
                txt = raw.decode("utf-8")
                if rel == "tests/test_paeonia_hub.py":
                    continue
                for token, label in forbidden_tokens:
                    self.assertNotIn(
                        token.lower(),
                        txt.lower(),
                        f"Compliance violation ({label}) found in {rel}",
                    )
                self.assertIsNone(
                    internal_build_re.search(txt),
                    f"Internal build ID leak detected in {rel}",
                )


if __name__ == "__main__":
    unittest.main()
