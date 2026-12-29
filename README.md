<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a><br /><br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="280" alt="PaeoniaOS" />
  </picture>
</p>

<p align="center">
  <strong>Bringing HarmonyOS &amp; OpenHarmony to non-native ARM64 and x86_64 hardware</strong>
</p>

<p align="center">
  <a href="https://paeoniaos.com/"><img alt="Docs" src="https://img.shields.io/badge/Docs-paeoniaos.com-D62846?logo=readthedocs&logoColor=white" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-23644C" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-GitHub-23644C?logo=github" /></a>
</p>

<p align="center">
  <a href="https://paeoniaos.com/">Documentation</a> |
  <a href="Documentation/ARCHITECTURE.md">Architecture</a> |
  <a href="Documentation/PORTING-CHECKLIST.md">Porting Checklist</a> |
  <a href="https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.md">Porting Matrix</a> |
  <a href="https://github.com/PaeoniaOS-Devices">PaeoniaOS-Devices</a>
</p>

> [!NOTE]
> PaeoniaOS is **not a standalone operating system** or distribution. It provides open-source hardware adaptation (BSP), mainline/GKI kernel tooling, graphical recovery (`PaeoniaOS Recovery`), and multi-SoC workspace manifests with zero proprietary firmware or commercial images hosted. Builds follow **Route A (Pure OSS)** (`OpenHarmony` + `Mesa 3D`) or **Route B (Local BYOF)** from read-only partitions pulled locally off your own unlocked device. See [`PaeoniaOS/.github/LEGAL.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.md).

## Dual-Organization Ecosystem (16 Dual-Org Public + 6 Personal Companion Repos)

The public footprint separates **16 dual-organization public repositories** (`11` under [`PaeoniaOS`](https://github.com/PaeoniaOS) and `5` under [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices)) from **6 personal companion repositories** maintained under `Hi-Jiajun` (`xiaomi-xring-o1-{kernel-modules,user-drivers,firmware}`, `xiaomi-dijun-devicetree`, `OmniSU`, `mt6639-wifi7-dijun`). Note that `PaeoniaOS/ohos-kernel-drivers` and `PaeoniaOS/mesa-ohos` are currently **Status: RFC / Directory Scaffold (No Source Code Yet)**.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-light.svg" />
    <img src="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-light.svg" alt="PaeoniaOS 22-Repository Dual-Organization Ecosystem" width="100%" />
  </picture>
</p>

## Quickstart

`./paeonia` is the single multi-repository bootstrap CLI for PaeoniaOS. It uses Python 3.11+ stdlib only, defaults to `--dry-run`, and **only includes public repositories by default** (pass `--include-private` only if you have org member access to private incubation repos):

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git && cd PaeoniaOS
./paeonia check-deps
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
```

<details>
<summary>Alternative: sync all public repositories with Google <code>repo</code></summary>

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

</details>

## `2+2` Device Split & Workspace Sync

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/porting-2plus2-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/porting-2plus2-light.svg" />
    <img src="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/porting-2plus2-light.svg" alt="PaeoniaOS 2+2 Porting Architecture and Workspace Workflow" width="100%" />
  </picture>
</p>

## Hardware Bring-Up Status (10 SoCs / 14 Devices)

Tracked in [`manifests/devices.toml`](manifests/devices.toml) and [`PaeoniaOS/devices/PORTING-MATRIX.md`](https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.md). Private incubation repos grant read-only `triage` to `team-all-porters` and move public only after a zero-binary clean-history export; `*-firmware` repos stay permanently private.

| Device | SoC | Stage | Hardware Summary | Maintainers |
| :--- | :--- | :--- | :--- | :--- |
| Xiaomi 15S Pro (`xiaomi/dijun`) | `XRING O1` | Stage 3 | Linux 6.18 patch stack, 12 public HALs, and Day-0 `SELinux Enforcing=1` verified. | `@Hi-Jiajun` |
| Huawei MatePad Air 2024 (Soft Light Edition) (`huawei/bky-w20n`) | `Kirin T90` | Stage 3 | `6.18.67-lts` Fix 4-P2 (`sdd87` `NO-GO`, `tmpfs`) + `5.10.43 #20` H1-B2 TEEOS; native `SLG .130` V2.5 `Enforcing=1`. | `@ljlVink`, `@Hi-Jiajun` |
| Xiaomi Pad 7 Ultra (`xiaomi/jinghu`) | `XRING O1` | Incubating | Slot-A standalone boot, `3200x2136@120Hz` desktop, 120Hz touch, and `hdcd` verified. | `@wfqefwqf`, `@ayyy7128`, `@Lw5959` |
| Huawei Qingyun L420x (`huawei/qingyun-l420x`) | `Kirin 9000C` | Stage 1 | Stock kernel boots with CPU/DRM live frames and Ethernet SSH; desktop blocked at `SA10`. | `@echx9` |
| Apple iPhone 6s / 6s Plus (`apple/snowcastle`) | `Apple A9` | Stage 1-2 | 16 KiB-page mainline Linux boots OHOS desktop with experimental Mesa PowerVR Vulkan. | `@NanoTurtle1145` |
| OPPO R11s (`oppo/r11s`) | `SDM660` | Incubating | Mainline Linux and `edk2-msm` UEFI ready; Mesa Freedreno `FD5xx` bring-up in progress. | `@NanoTurtle1145` |

<details>
<summary>View all 8 additional incubating 2+2 devices</summary>

| Device | SoC | Shared Pool / Public Base | Maintainers |
| :--- | :--- | :--- | :--- |
| Xiaomi Pad 7S Pro 12.5 (`xiaomi/violin`) | `XRING O1` | Public `xiaomi-xring-o1-{bsp,kernel}` | `@ChaYeWuu` |
| OnePlus Pad 3 Pro (`oneplus/opd2513`) | `SM8850` | Private `qualcomm-common` | `@ljlVink` |
| Honor WIN (`honor/aap-an00`) | `SM8850` | Private `qualcomm-common` | `@Moss37` |
| Xiaomi Pad 6S Pro 12.4 (`xiaomi/sheng`) | `SM8550` | Private `qualcomm-common` | `@Mark8924` |
| Huawei MatePad 11 (`huawei/dby-w09`) | `SM8250` | Private `qualcomm-common` | `@UBC2008` |
| Xiaomi Pad 5 Pro (`xiaomi/elish`) | `SM8250-AC` | Private `qualcomm-common` | `@Lw5959` |
| Motorola Moto G54 5G (`motorola/cancunf`) | `MT6855` | Private `mediatek-mt6855-{bsp,kernel}` | `@Cookie222333` |
| Xiaomi Mi TV Master 77 OLED (`xiaomi/tschick`, `L77M7-Z1`) | `MT5895` | Private `mediatek-mt5895-{bsp,kernel}` (TV, Stage 0, Linux 6.18 LTS / PanVK) | `@Hi-Jiajun` |

</details>

## Core Repositories

| Repository | License | Role |
| :--- | :--- | :--- |
| [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) | `Apache-2.0` | Cross-silicon Stage-1 boot, Bionic Sidecar, GPU cross-ABI bridge, Android container runtime, and device extensions. |
| [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) | `Apache-2.0` | `device.yaml` schema, Route A/B BYOF planner, 16-worker EROFS tools, and `MS_BIND` hot-mount debug tool. |
| [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) | `MIT` | Pure-Python offline Linux GKI 6.x ABI, KMI, KCFI, BTF, and DTBO verifier. |
| [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) | `Apache-2.0` | Cross-silicon graphical recovery (`PaeoniaOS Recovery`) with LVGL, Fastbootd, and HDC Sideload. |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only` | **RFC / Directory Scaffold (No Source Code Yet)** — planned home for shared OHOS kernel drivers and LTS Kconfigs. |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT` | **RFC / Directory Scaffold (No Source Code Yet)** — planned home for OHOS Mesa 3D WSI, Vulkan ICD templates, and GPU recipes. |
| [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) | `Apache-2.0` | Declarative device registry and authoritative porting matrix. |
| [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin) | Per-plugin | Optional standalone plugins isolated per directory without static linking into core. |
| [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) | `CC-BY-4.0` | Bilingual VitePress documentation site served at [`paeoniaos.com`](https://paeoniaos.com/). |
| [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) | `MIT` | Organization policies, dual-theme brand diagrams, issue templates, and shared CI gates. |

## References & Credits

- Core upstream platforms: [OpenHarmony](https://www.openharmony.cn/) ([GitCode](https://gitcode.com/openharmony)), [Linux Kernel](https://www.kernel.org/) ([Docs](https://docs.kernel.org/)), [Android Open Source Project (AOSP)](https://source.android.com/), and [Android GKI](https://source.android.com/docs/core/architecture/kernel/generic-kernel-image)
- Graphics, UI & workspace tooling: [Mesa 3D](https://www.mesa3d.org/), [LVGL](https://github.com/lvgl/lvgl), [`libhybris`](https://github.com/libhybris/libhybris), [Google `repo`](https://gerrit.googlesource.com/git-repo), and [SPDX License List](https://spdx.org/licenses/)
- Full categorized catalog (52 verified upstream links): [paeoniaos.com/community/references](https://paeoniaos.com/community/references) and [Acknowledgements](https://paeoniaos.com/community/acknowledgements#acknowledgements)

## Docs & Community

- Architecture & checklist: [`Documentation/ARCHITECTURE.md`](Documentation/ARCHITECTURE.md) | [`Documentation/PORTING-CHECKLIST.md`](Documentation/PORTING-CHECKLIST.md) | [`paeoniaos.com`](https://paeoniaos.com/)
- Community & intake: [Discussions](https://github.com/PaeoniaOS/PaeoniaOS/discussions) | QQ Group `913205784` | [New Device / RFC Issues](https://github.com/PaeoniaOS/.github/issues/new/choose)
- Contributing & security: [`CONTRIBUTING.md`](CONTRIBUTING.md) (DCO 1.1 `git commit -s` required) | [`SECURITY.md`](SECURITY.md)
- License: [Apache-2.0](LICENSE) ([`NOTICE`](NOTICE)). Independent open-source project, unaffiliated with Huawei, OpenAtom Foundation, Xiaomi, Qualcomm, MediaTek, Apple, or any hardware vendor.
