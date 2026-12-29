**English** | [简体中文](ARCHITECTURE.zh-CN.md)

# PaeoniaOS Architecture & Multi-SoC Decoupling

PaeoniaOS is an open-source hardware adaptation and porting ecosystem for running **HarmonyOS & OpenHarmony** on non-native ARM64 and x86_64 devices. It is **not a standalone operating system or OS distribution**. This document defines the dual-route model, the 5 cross-silicon runtime modules, the shared kernel and Mesa reuse pools, and the `2+2` silicon/device repository boundary.

---

## 1. Dual-Route Model ("One Base, Two Tops")

Shared southbound infrastructure (`southbound-oss`) serves two strictly compliant top-layer build routes while keeping proprietary blobs at **0 bytes** in every public repository:

| Dimension | Route A: Pure Open-Source `ohos-oss` | Route B: Local BYOF Synthesis (`hmos-donor`) |
| :--- | :--- | :--- |
| **Base System** | Upstream open-source `OpenHarmony` (`Apache-2.0`) | Read-only partitions from the device owner's own unlocked hardware (**Bring Your Own Firmware**), combined locally via `PaeoniaOS/builder` |
| **Graphics Stack** | Open-source `Mesa 3D` (`Turnip`, `Freedreno`, `PowerVR`, `PanVK`, `Venus`) or DRM/KMS software fallback | Hardware GPU via open-source driver or in-process `hybris-bridge` against local vendor userland |
| **Redistribution Boundary** | 100% open-source build from public trees | Zero proprietary firmware hosted; only open-source tooling and declarative `device.yaml` specs are published |
| **Primary Engineering Goal** | Day-1 bring-up, mainline/GKI kernel verification, open Mesa graphics, long-term open stack | Full hardware enablement with minimal invasiveness (`bind-mount` preferred over repacking `system.img`) |

### Objective `>= 2/3` Strategic Pivot Criteria toward Pure-OSS `ohos-oss`

Major community investment pivots primarily to Route A (`ohos-oss`) once **at least 2 of 3 objective criteria** hold simultaneously:

1. Open-source compatibility layers stably cover mainstream daily-driver applications.
2. Open-source `window_scene_board` and system application suites achieve community-sustainable maintainability.
3. Local BYOF synthesis becomes unsustainable due to upstream constraints, or the pure open-source stack reaches consumer-grade parity.

---

## 2. Five Cross-Silicon Core Runtime Modules (`PaeoniaOS/core`)

To guarantee that silicon teams never copy-paste core infrastructure, generic runtime modules live exclusively in [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) (`Apache-2.0`):

1. **`early-bringup`**: Pre-init `stage1-init`, persistent `misc` ring-buffer / UART / ConfigFS `USB ACM` first-second logging, `usb-udc-guard`, and reliable rollback hooks.
2. **`sidecar-runtime`**: Isolated C11 sidecar daemon hosting property area shims, mount orchestration, audio/sensor/Bluetooth helpers, and strict seccomp/cgroup boundaries.
3. **`hybris-bridge`**: In-process Bionic loader and GPU routing layer (`TPIDR_EL0` safe TLS switching, WSI bridge, lazy symbol binding) cleanly separated from southbound interfaces.
4. **`device-parts`**: Hardware-agnostic userland components including the native bootanimation player and capability-driven `control-center` consuming `capabilities.json`.
5. **`android-container`**: Low-overhead container runtime boundary (`XComponent` or DRM/Wayland viewport handoff, `FUSE_PASSTHROUGH`, `cgroup.freeze`) engineered so future pure-OSS container backends plug in without modifying `southbound-oss`.

---

## 3. Cross-Silicon Shared Reuse Pools

```mermaid
flowchart TD
    Hub["PaeoniaOS/PaeoniaOS (Manifests & ./paeonia CLI)"]
    Core["PaeoniaOS/core (5 Runtime Modules)"]
    Tools["PaeoniaOS/builder + gki-sdk + recovery"]
    KPool["PaeoniaOS/ohos-kernel-drivers (GPL-2.0-only)"]
    GPool["PaeoniaOS/mesa-ohos (MIT)"]
    QPool["PaeoniaOS-Devices/qualcomm-common (Apache-2.0)"]
    SoC["PaeoniaOS-Devices/<vendor>-<soc>-{bsp,kernel}"]
    Board["PaeoniaOS-Devices/<brand>-<codename>-{overlay,firmware}"]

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

| Reuse Pool | License & Visibility | Shared Scope |
| :--- | :--- | :--- |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only` (Public) | Cross-silicon OpenHarmony kernel drivers (`accesstokenid/`, `ashmem/`, `ion-compat/`) and multi-LTS Kconfig fragments (`5.10`, `6.6`, `6.12`, `6.18`, mainline) |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT` (Public) | OpenHarmony WSI (`wsi-ohos/`), Vulkan ICD templates (`icd/`), and GPU driver recipes (`Turnip`, `Freedreno FD5xx`, `PowerVR pvr + Zink`, `PanVK`, `Venus`) |
| [`PaeoniaOS-Devices/qualcomm-common`](https://github.com/PaeoniaOS-Devices/qualcomm-common) | `Apache-2.0` (Private Incubation) | Cross-generation Qualcomm userspace adaptation (`qrtr-glink/`, `audio-spf/`, `fastrpc/`, `wcn-connectivity/`) shared by `SM8850`, `SM8550`, `SM8250`, and `SDM660` teams |

---

## 4. `2+2` Silicon/Device Decoupling & Visibility Fuse

Every active device under [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) maps to four repositories with strict license and visibility boundaries:

| Repository Pattern | License | Visibility Lifecycle | Responsibility |
| :--- | :--- | :--- | :--- |
| `<vendor>-<soc>-bsp` | `Apache-2.0` | Private incubation -> Public export at Stage 3+ | Shared SoC HALs, VDI/HDI bridges, recovery bindings, and `profiles/<vendor>/<codename>/` |
| `<vendor>-<soc>-kernel` | `GPL-2.0-only` | Private incubation -> Public export at Stage 3+ | Pure-text kernel patch stacks, `.dts`/`.dtsi` DeviceTrees, defconfigs, and out-of-tree `.c` modules |
| `<brand>-<codename>-overlay` | `Apache-2.0` | Private incubation -> Public export at Stage 3+ | Per-device board overrides, display/touch/audio tuning, and board-specific `BUILD.gn` / `common/` hooks |
| `<brand>-<codename>-firmware` | None (No OSS redistribution) | **Permanent Private** (never flipped public) | Local BYOF firmware extraction manifests (`SHA256SUMS.example`), calibration slot maps, and private staging |

### Automated Visibility & Compliance Fuse

1. **Private-Only Suffix Hard Lock**: `PaeoniaOS/.github/.github/workflows/reusable-hygiene-gate.yml@main` fails fast (`exit 1`) if any **Public** repository ends with `-firmware`, `-dev`, or `-private`, or runs with `incubation_mode: true`.
2. **Transparent Cross-Team Readability**: All private repositories in `PaeoniaOS-Devices` grant read-only `triage` to `@PaeoniaOS-Devices/team-all-porters`, while write (`maintain`) permissions stay isolated per silicon team.
3. **Clean-History Public Graduation**: A repository that ever contained draft binary artifacts during private incubation is never flipped public directly; only a zero-binary clean-history snapshot passing strict public CI is exported.
