<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a><br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="280" alt="PaeoniaOS" />
  </picture><br />
  <a href="https://paeoniaos.com/"><img alt="Docs" src="https://img.shields.io/badge/Docs-paeoniaos.com-D62846?logo=readthedocs&logoColor=white" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-23644C" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-GitHub-23644C?logo=github" /></a>
</p>

# PaeoniaOS

Open-source hardware adaptation (BSP), mainline/GKI kernel tooling, graphical recovery, and workspace manifests for running **HarmonyOS & OpenHarmony** on non-native ARM64 and x86_64 hardware.

PaeoniaOS is not a standalone OS distribution. No vendor firmware, proprietary binaries, or commercial system images are hosted here; builds use either upstream `OpenHarmony` + `Mesa 3D` (Route A) or local BYOF synthesis from partitions read off your own unlocked device (Route B). See [`LEGAL.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.md).

## Status

9 SoCs and 13 active devices are tracked in [`manifests/devices.toml`](manifests/devices.toml) and [`PaeoniaOS/devices/PORTING-MATRIX.md`](https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.md). Private incubation repos under `PaeoniaOS-Devices` stay readable to `team-all-porters` (`triage`) and move to public only after a zero-binary clean-history export; `*-firmware` repos stay permanently private.

| Device (`id`) | SoC | Current Hardware Status | Maintainers |
| :--- | :--- | :--- | :--- |
| Xiaomi 15S Pro (`xiaomi/dijun`) | `XRING O1` | Stage 3: hardware adaptation active; Day-0 `SELinux Enforcing=1` (`neverallow == 0`); Linux 6.18 patch stack & 12 HAL subsystems public | `@Hi-Jiajun` |
| Xiaomi Pad 7 Ultra (`xiaomi/jinghu`) | `XRING O1` | Incubating: Slot-A standalone boot, `3200x2136@120Hz` SceneBoard desktop, `120Hz` Goodix GT7997F THP touch, `hdcd`, persistent `o80_data_a`; Wi-Fi, 8-speaker audio & Enforcing pending | `@wfqefwqf`, `@ayyy7128`, `@Lw5959` |
| Huawei Qingyun L420x (`huawei/qingyun-l420x`) | `Kirin 9000C` | Stage 1: boots stock desktop kernel with CPU/DRM frames (`drm-query`, splash, software desktop) and Ethernet SSH; native OHOS desktop blocked at `SA10`, GPU/HVGR not started | `@echx9` |
| Apple iPhone 6s / 6s Plus (`apple/snowcastle`) | `Apple A9` | Stage 1-2: 16 KiB-page mainline Linux boots OHOS desktop on hardware; experimental Mesa PowerVR (`pvr` + Zink) Vulkan | `@NanoTurtle1145` |
| OPPO R11s (`oppo/r11s`) | `SDM660` | Incubating: mainline Linux + `edk2-msm` UEFI base ready; OHOS bring-up & Mesa Freedreno `FD5xx` in progress | `@NanoTurtle1145` |
| Xiaomi Pad 7S Pro 12.5 (`xiaomi/violin`) | `XRING O1` | Incubating: `2+2` workspace ready (shares public `xiaomi-xring-o1-{bsp,kernel}`) | `@ChaYeWuu` |
| Huawei MatePad Air 2024 (Soft Light Edition) (`huawei/bky-w20n`) | `Kirin T90` | Incubating: `2+2` workspace ready (shares public `hisilicon-charlotte-{bsp,kernel}`) | `@ljlVink`, `@Hi-Jiajun` |
| OnePlus Pad 3 Pro (`oneplus/opd2513`) | `SM8850` | Incubating: `2+2` workspace ready, shares `qualcomm-common` | `@ljlVink` |
| Honor WIN (`honor/aap-an00`) | `SM8850` | Incubating: `2+2` workspace ready, shares `qualcomm-common` | `@Moss37` |
| Xiaomi Pad 6S Pro 12.4 (`xiaomi/sheng`) | `SM8550` | Incubating: `2+2` workspace ready, shares `qualcomm-common` | `@Mark8924` |
| Huawei MatePad 11 (`huawei/dby-w09`) | `SM8250` | Incubating: `2+2` workspace ready, shares `qualcomm-common` | `@UBC2008` |
| Xiaomi Pad 5 Pro (`xiaomi/elish`) | `SM8250-AC` | Incubating: `2+2` workspace ready, shares `qualcomm-common` | `@Lw5959` |
| Motorola Moto G54 5G (`motorola/cancunf`) | `MT6855` | Incubating: `2+2` workspace ready | `@Cookie222333` |

## Quickstart

`./paeonia` uses Python 3.11+ stdlib only (`--dry-run` by default):

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git && cd PaeoniaOS
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
```

Or sync all public repos with Google `repo`:

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

## Repositories

| Repo | License | Scope |
| :--- | :--- | :--- |
| [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) | `Apache-2.0` | Cross-silicon `early-bringup`, `sidecar-runtime`, `hybris-bridge`, `device-parts`, container runtime |
| [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) | `Apache-2.0` | `device.yaml` schema, Route A/B BYOF planner, EROFS tools, `hotbind` harness |
| [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) | `MIT` | Pure-Python offline GKI 6.x ABI/KMI/KCFI/BTF/DTBO verifier |
| [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) | `Apache-2.0` | Cross-silicon graphical recovery (`LVGL`, `Fastbootd`, `HDC Sideload`) |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only` | Shared OHOS kernel drivers (`accesstokenid`, `ashmem`, `ion-compat`) and LTS Kconfigs |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT` | OpenHarmony Mesa WSI, Vulkan ICD templates, `Turnip`/`Freedreno`/`PowerVR`/`PanVK`/`Venus` recipes |
| [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) | `Apache-2.0` | Device manifests (`devices/<vendor>/<codename>/`) and `PORTING-MATRIX.md` |
| [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin) | Per-plugin | Optional standalone plugins with license isolation |
| [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) | `CC-BY-4.0` | Bilingual VitePress docs site at [`paeoniaos.com`](https://paeoniaos.com/) |
| [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) | `MIT` | Org profile, legal/device guidelines, issue templates, shared CI gates |

Device adaptation lives in [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) under a `2+2` split: shared `<vendor>-<soc>-bsp` (`Apache-2.0`) + `<vendor>-<soc>-kernel` (`GPL-2.0-only`), paired with per-device `<brand>-<codename>-overlay` (`Apache-2.0`) + permanent-private `<brand>-<codename>-firmware`. Qualcomm targets also share [`qualcomm-common`](https://github.com/PaeoniaOS-Devices/qualcomm-common).

## Docs & Community

- Architecture & checklist: [`Documentation/ARCHITECTURE.md`](Documentation/ARCHITECTURE.md) | [`Documentation/PORTING-CHECKLIST.md`](Documentation/PORTING-CHECKLIST.md) | [`paeoniaos.com`](https://paeoniaos.com/)
- Community & intake: [Discussions](https://github.com/PaeoniaOS/PaeoniaOS/discussions) | QQ Group `913205784` | [New Device / RFC Issues](https://github.com/PaeoniaOS/.github/issues/new/choose)
- Contributing & security: [`CONTRIBUTING.md`](CONTRIBUTING.md) (DCO 1.1 `git commit -s` required) | [`SECURITY.md`](SECURITY.md)
- License: [Apache-2.0](LICENSE) ([`NOTICE`](NOTICE)). Independent open-source project; not affiliated with Huawei, OpenAtom Foundation, Xiaomi, Qualcomm, MediaTek, Apple, or any hardware vendor.
