**English** | [简体中文](ARCHITECTURE.zh-CN.md)

# PaeoniaOS Architecture

PaeoniaOS provides open-source hardware adaptation and kernel/recovery tooling for running **HarmonyOS & OpenHarmony** on non-native ARM64 and x86_64 devices. It is not a standalone OS distribution.

## Dual-Route Model

One shared southbound layer (`southbound-oss`) supports two build routes while keeping proprietary blobs at 0 bytes across every public repository:

| Area | Route A (`ohos-oss`) | Route B (`hmos-donor`) |
| :--- | :--- | :--- |
| System | Upstream `OpenHarmony` (`Apache-2.0`) | Local read-only partitions + `builder` |
| Graphics | `Mesa 3D` or DRM/KMS software path | Open Mesa or `hybris-bridge` |
| Hosting | Built directly from public trees | Zero vendor blobs hosted remotely |
| Primary use | Bring-up, kernel, open Mesa work | Hardware enablement (`bind-mount`) |

Primary effort shifts to Route A (`ohos-oss`) once at least 2 of 3 conditions hold:
1. Open compatibility layers cover mainstream daily apps reliably.
2. Open `window_scene_board` and core system apps are maintainable by the community.
3. Local BYOF becomes unviable upstream, or the pure-OSS stack matches daily-driver usability.

## Core Runtime (`PaeoniaOS/core`)

Shared runtime code lives in [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) (`Apache-2.0`) so SoC repos do not duplicate it:

- `early-bringup`: pre-init `stage1-init`, persistent `misc` ring-buffer / UART / ConfigFS `USB ACM` first-second logging, USB composite channel monitor (`usb-udc-guard`), and rollback hooks.
- `sidecar-runtime`: standalone C11 daemon for property shims, mount orchestration (`ro,norecovery` read-only mount protection), and audio/sensor/Bluetooth helpers under seccomp and cgroup isolation.
- `hybris-bridge`: in-process Bionic loader and GPU cross-ABI bridge (`TPIDR_EL0` dual-TLS switch, WSI bridge, lazy symbol binding), kept separate from southbound interfaces.
- `device-parts`: hardware-agnostic components, including the 120 Hz native bootanimation player and capability-driven `control-center` reading `capabilities.json`.
- `android-container`: Android container runtime viewport boundary (`XComponent` or DRM/Wayland handoff, `FUSE_PASSTHROUGH`, `cgroup.freeze`) allowing future pure-OSS container backends without changing `southbound-oss`.

## Shared Driver Pools

```mermaid
flowchart TD
    Hub["PaeoniaOS/PaeoniaOS (Manifests & ./paeonia CLI)"]
    Core["PaeoniaOS/core (5 Runtime Modules)"]
    Tools["PaeoniaOS/builder + gki-sdk + recovery"]
    KPool["PaeoniaOS/ohos-kernel-drivers (RFC Scaffold)"]
    GPool["PaeoniaOS/mesa-ohos (RFC Scaffold)"]
    QPool["PaeoniaOS-Devices/qualcomm-common (Private)"]
    SoC["PaeoniaOS-Devices/vendor-soc-bsp & kernel"]
    Board["PaeoniaOS-Devices/brand-codename-overlay & firmware"]

    Hub --> Core
    Hub --> Tools
    Hub --> KPool
    Hub --> GPool
    KPool --> SoC
    GPool --> SoC
    QPool --> SoC
    Core --> Board
    Tools --> Board
    SoC --> Board
```

| Pool | License & Status | Scope |
| :--- | :--- | :--- |
| [`ohos-kernel-drivers`][kdrv] | `GPL-2.0` (`RFC scaffold`) | Planned OHOS kernel drivers & Kconfigs |
| [`mesa-ohos`][mesa] | `MIT` (`RFC scaffold`) | Planned Mesa WSI & GPU recipes |
| `qualcomm-common` | `Apache-2.0` (Private) | Shared Qualcomm userland (`qrtr`/`spf`) |

## `2+2` Device Split & Visibility Fuse

Each device under [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) maps to four repos so SoC code and board overrides stay separate:

| Repo Pattern | License | Visibility | Contents |
| :--- | :--- | :--- | :--- |
| `<vendor>-<soc>-bsp` | `Apache-2.0` | Private -> Stage 3+ | Shared SoC HALs, VDI/HDI, `profiles/` |
| `<vendor>-<soc>-kernel` | `GPL-2.0` | Private -> Stage 3+ | Kernel patches, `.dts`, out-of-tree `.c` |
| `<brand>-<codename>-overlay` | `Apache-2.0` | Private -> Stage 3+ | Board overrides & tuning hooks |
| `<brand>-<codename>-firmware` | None | Permanent private | Text BYOF checklists & calibration maps |

Visibility and history rules enforced by CI:
- `reusable-hygiene-gate.yml@main` fails (`exit 1`) if a public repo ends in `-firmware`, `-dev`, or `-private`, or sets `incubation_mode: true`.
- Private repos in `PaeoniaOS-Devices` grant read-only `triage` to all porting members; `maintain` write access stays scoped to each silicon team.
- Any private repo that held draft binaries during bring-up is never flipped public in place; graduation exports a clean zero-binary Git history that passes public CI.

[kdrv]: https://github.com/PaeoniaOS/ohos-kernel-drivers
[mesa]: https://github.com/PaeoniaOS/mesa-ohos
