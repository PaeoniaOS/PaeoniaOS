<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="300" alt="PaeoniaOS" />
  </picture>
</p>

<p align="center">
  <strong>Bringing HarmonyOS to more devices</strong>
</p>

<p align="center">
  <a href="https://paeoniaos.com/"><img alt="Docs: paeoniaos.com" src="https://img.shields.io/badge/Docs-paeoniaos.com-D62846?logo=readthedocs&logoColor=white" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-23644C" /></a>
  <a href="#hardware--engineering-status"><img alt="Active Matrix: 9 SoCs | 13 Devices" src="https://img.shields.io/badge/Active_Matrix-9_SoCs_%7C_13_Devices-AD1D38" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-Join-23644C?logo=github" /></a>
</p>

# PaeoniaOS

**PaeoniaOS** is the flagship entry repository, declarative manifest hub, and multi-SoC workspace bootstrapper for bringing **HarmonyOS & OpenHarmony** to non-native ARM64 and x86_64 hardware through open-source hardware adaptation (BSP), mainline/GKI kernel tooling, graphical recovery, and shared cross-silicon driver pools.

> **Project Scope & Compliance**: **PaeoniaOS is not a standalone operating system or OS distribution.** Zero proprietary firmware, OEM blobs, or commercial prebuilt system images are hosted anywhere in `PaeoniaOS` or `PaeoniaOS-Devices`. Two strictly compliant build routes are supported:
> - **Route A (`ohos-oss`)**: 100% open-source upstream `OpenHarmony` (`Apache-2.0`) paired with open-source `Mesa 3D` graphics (`Turnip`, `Freedreno`, `PowerVR`, `PanVK`, `Venus`) and community kernel patches.
> - **Route B (`hmos-donor` / BYOF)**: Local synthesis on the device owner's machine combining read-only partitions from their own unlocked hardware (**Bring Your Own Firmware**) with open-source PaeoniaOS adaptation layers.
>
> Full compliance boundaries and non-affiliation notice: [`LEGAL.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.md).

---

## Hardware & Engineering Status

"Verified on real hardware", "Boots in Stage 1-2", "Provisioned in a private `2+2` workspace", and "Passes host unit tests" are distinct engineering states. We track them separately across **9 active SoCs and 13 confirmed devices** (machine-readable source of truth: [`manifests/devices.toml`](manifests/devices.toml), synchronized with [`PaeoniaOS/devices/PORTING-MATRIX.md`](https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.md)):

### 1. Real-Hardware Deep Verification (`Stage 3`)

| Device (`id`) | SoC | Form | Engineering Status | Silicon Team & Public Repos |
| :--- | :--- | :---: | :--- | :--- |
| **Xiaomi 15S Pro** (`xiaomi/dijun`) | Xiaomi `XRING O1` | `phone` | **Stage 3**: Hardware adaptation active; Day-0 `SELinux Enforcing=1` verified (`neverallow == 0`); Linux 6.18 patch stack & 12 shared HAL subsystems | `team-xiaomi-xring-o1` (`@Hi-Jiajun`)<br>[`xiaomi-xring-o1-bsp`](https://github.com/PaeoniaOS-Devices/xiaomi-xring-o1-bsp) / [`xiaomi-xring-o1-kernel`](https://github.com/PaeoniaOS-Devices/xiaomi-xring-o1-kernel) |

### 2. Desktop Bring-up & Hardware Acceleration in Progress (`Stage 1-2`)

| Device (`id`) | SoC | Form | Engineering Status | Silicon Team & Repos |
| :--- | :--- | :---: | :--- | :--- |
| **Huawei Qingyun L420x** (`huawei/qingyun-l420x`) | HiSilicon `Kirin 9000C` (`charlotte`) | `laptop` | **Stage 1**: Minimal boot on unmodified stock desktop kernel; live CPU/DRM frames (`drm-query`, splash, software desktop); Ethernet SSH/SCP primary; native OHOS desktop blocked at `SA10`, GPU/HVGR not started | `team-hisilicon-charlotte` (`@echx9`)<br>[`hisilicon-charlotte-bsp`](https://github.com/PaeoniaOS-Devices/hisilicon-charlotte-bsp) / [`hisilicon-charlotte-kernel`](https://github.com/PaeoniaOS-Devices/hisilicon-charlotte-kernel) *(Public)* |
| **Apple iPhone 6s / 6s Plus** (`apple/snowcastle`) | Apple `A9` (`S8000 / S8003`) | `phone` | **Stage 1-2**: 16 KiB-page mainline Linux kernel boots OpenHarmony desktop on real hardware with experimental Mesa PowerVR (`pvr` + Zink) Vulkan acceleration; migrating inside `2+2` workspace | `team-apple-a9` (`@NanoTurtle1145`)<br>`apple-a9-{bsp,kernel}` *(Private Incubation)* |

### 3. Silicon Private Incubation Ready (`2+2` Workspace Ready)

| Device (`id`) | SoC | Form | Engineering Status | Silicon Team & Maintainers |
| :--- | :--- | :---: | :--- | :--- |
| **Xiaomi Pad 7 Ultra** (`xiaomi/jinghu`) | Xiaomi `XRING O1` | `tablet` | Stage 0-1 bring-up sharing public `xiaomi-xring-o1-{bsp,kernel}` | `team-xiaomi-xring-o1` (`@wfqefwqf`, `@ayyy7128`, `@Lw5959`) |
| **Xiaomi Pad 7S Pro 12.5** (`xiaomi/violin`) | Xiaomi `XRING O1` | `tablet` | `2+2` workspace ready sharing public `xiaomi-xring-o1-{bsp,kernel}` | `team-xiaomi-xring-o1` (`@ChaYeWuu`) |
| **Huawei MatePad Air 2024 (Soft Light Edition)** (`huawei/bky-w20n`) | HiSilicon `Kirin T90` (`charlotte`) | `tablet` | `2+2` workspace ready sharing public `hisilicon-charlotte-{bsp,kernel}` | `team-hisilicon-charlotte` (`@ljlVink`, `@Hi-Jiajun`) |
| **OnePlus Pad 3 Pro** (`oneplus/opd2513`) | Qualcomm `SM8850` (Snapdragon 8 Elite Gen 5) | `tablet` | `2+2` workspace ready; shares `qualcomm-common` | `team-qualcomm-sm8850` (`@ljlVink`) |
| **Honor WIN** (`honor/aap-an00`) | Qualcomm `SM8850` (Snapdragon 8 Elite Gen 5) | `phone` | `2+2` workspace ready; shares `qualcomm-common` | `team-qualcomm-sm8850` (`@Moss37`) |
| **Xiaomi Pad 6S Pro 12.4** (`xiaomi/sheng`) | Qualcomm `SM8550` (Snapdragon 8 Gen 2) | `tablet` | `2+2` workspace ready; shares `qualcomm-common` | `team-qualcomm-sm8550` (`@Mark8924`) |
| **Huawei MatePad 11** (`huawei/dby-w09`) | Qualcomm `SM8250` (Snapdragon 865) | `tablet` | `2+2` workspace ready; shares `qualcomm-common` | `team-qualcomm-sm8250` (`@UBC2008`) |
| **Xiaomi Pad 5 Pro** (`xiaomi/elish`) | Qualcomm `SM8250-AC` (Snapdragon 870) | `tablet` | `2+2` workspace ready; shares `qualcomm-common` | `team-qualcomm-sm8250` (`@Lw5959`) |
| **OPPO R11s** (`oppo/r11s`) | Qualcomm `SDM660` (Snapdragon 660) | `phone` | Mainline Linux + `edk2-msm` UEFI base ready; OHOS porting & Mesa Freedreno `FD5xx` track in progress | `team-qualcomm-sdm660` (`@NanoTurtle1145`) |
| **Motorola Moto G54 5G** (`motorola/cancunf`) | MediaTek `MT6855` (Dimensity 7020) | `phone` | `2+2` workspace ready; private incubation | `team-mediatek-mt6855` (`@Cookie222333`) |

> **Note**: Private incubation repositories under `PaeoniaOS-Devices` are readable by all members of `@PaeoniaOS-Devices/team-all-porters` (`triage`) and graduate to public visibility only after a zero-binary clean-history export. Every `*-firmware` repository stays permanently private.

---

## Quickstart

Clone this hub repository (zero external Python dependencies; requires Python 3.11+):

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git
cd PaeoniaOS

# Inspect cross-silicon core components and all 9 SoCs / 13 active devices
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun

# Preview a safe workspace checkout plan (--dry-run is the default)
./paeonia init --device xiaomi/dijun --dry-run

# Optional: preview OpenHarmony symlink layout or execute the clone plan
./paeonia init --device xiaomi/dijun --layout ohos-symlink --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
```

Prefer Google `git-repo` to sync the complete public tree (core tooling, shared driver pools, and public silicon BSP/kernel repositories):

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

---

## Key Repositories

### `PaeoniaOS` Core & Shared Driver Pools (9 Core Repositories + Governance)

| Repository | Layer | License | Responsibility |
| :--- | :--- | :--- | :--- |
| [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) | Runtime | `Apache-2.0` | Cross-silicon `early-bringup` PID1, `sidecar-runtime`, `hybris-bridge` GPU bridge, `device-parts`, and container runtime |
| [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) | Tooling | `Apache-2.0` | Declarative `device.yaml` schema, Route A/B BYOF synthesis planner, unified 16-worker EROFS tooling, and `hotbind` harness |
| [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) | Verification | `MIT` | Pure-Python offline verifier for Linux GKI 6.x ABI, KMI, KCFI, BTF, and DeviceTree overlays |
| [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) | Recovery | `Apache-2.0` | Cross-silicon graphical recovery engine (`LVGL` UI, `Fastbootd`, `HDC Sideload`, boot control core) |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | Kernel Pool | `GPL-2.0-only` | Cross-silicon OHOS kernel drivers & Kconfig fragments (`accesstokenid`, `ashmem`, `ion-compat`, multi-LTS configs) |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | Graphics Pool | `MIT` | Cross-silicon Mesa 3D OpenHarmony WSI, Vulkan ICD templates, and `Turnip`/`Freedreno`/`PowerVR`/`PanVK`/`Venus` recipes |
| [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) | Registry | `Apache-2.0` | Authoritative board manifest index (`devices/<vendor>/<codename>/`) and `PORTING-MATRIX.md` |
| [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin) | Plugins | Multi-license | Optional standalone plugins under strict per-plugin license isolation |
| [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) | Docs Portal | `CC-BY-4.0` | Bilingual VitePress documentation portal served at [`paeoniaos.com`](https://paeoniaos.com/) |
| [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) | Governance | `MIT` | Organization profile, compliance policy, brand kit, issue templates, and shared CI gates |

### `PaeoniaOS-Devices` Standard `2+2` Silicon Architecture

Hardware adaptation in [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) separates shared SoC layers from per-device board layers so sibling devices never fork duplicate BSPs:

- **SoC Shared Pair (`2`)**: `<vendor>-<soc>-bsp` (`Apache-2.0`) + `<vendor>-<soc>-kernel` (`GPL-2.0-only`), plus cross-generation [`qualcomm-common`](https://github.com/PaeoniaOS-Devices/qualcomm-common) (`qrtr-glink`, `audio-spf`, `fastrpc`, `wcn-connectivity`).
- **Device Paired Repos (`+2`)**: `<brand>-<codename>-overlay` (`Apache-2.0`, board-specific overrides) + `<brand>-<codename>-firmware` (**permanent private** firmware manifest/BYOF quarantine, enforced by CI visibility fuse).

<p align="center">
  <img src="assets/ecosystem-map.svg" width="900" alt="PaeoniaOS Multi-Repository Ecosystem Map" />
</p>

---

## Engineering Documentation & Manifests

- **Architecture & Dual-Route Design**: [`Documentation/ARCHITECTURE.md`](Documentation/ARCHITECTURE.md) ([简体中文](Documentation/ARCHITECTURE.zh-CN.md))
- **One-Page Porting Checklist**: [`Documentation/PORTING-CHECKLIST.md`](Documentation/PORTING-CHECKLIST.md) ([简体中文](Documentation/PORTING-CHECKLIST.zh-CN.md))
- **Declarative Catalogs**: [`manifests/components.toml`](manifests/components.toml), [`manifests/devices.toml`](manifests/devices.toml), [`manifests/default.xml`](manifests/default.xml)
- **Official Docs Portal**: [`https://paeoniaos.com/`](https://paeoniaos.com/)

---

## Community, Contributing & License

- **GitHub Discussions**: [`PaeoniaOS/PaeoniaOS/discussions`](https://github.com/PaeoniaOS/PaeoniaOS/discussions)
- **QQ Group**: `913205784`
- **New Device Intake / Shared Module Claim**: Open an issue in [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github/issues/new/choose)
- **Contributing & Security**: See [`CONTRIBUTING.md`](CONTRIBUTING.md) (DCO 1.1 `git commit -s` required) and [`SECURITY.md`](SECURITY.md)
- **License**: Licensed under the [Apache License, Version 2.0](LICENSE) (see [`NOTICE`](NOTICE)). PaeoniaOS is an independent open-source project and is not affiliated with Huawei, OpenAtom Foundation, Xiaomi, Qualcomm, MediaTek, Apple, or any hardware vendor.
