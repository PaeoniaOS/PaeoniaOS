**English** | [简体中文](PORTING-CHECKLIST.zh-CN.md)

# Porting Checklist

Practical steps from Day-0 hardware safety to `2+2` repo onboarding and Stage 3+ public graduation. Formal stage criteria are in [`DEVICE-GUIDELINES.md`](https://github.com/PaeoniaOS/.github/blob/main/DEVICE-GUIDELINES.md).

## Phase 0: Hardware Safety

- [ ] Mount `persist`, `modem`, `nv`, and factory calibration partitions `ro,norecovery` before userland starts.
- [ ] Verify stock `boot`/`init_boot`/`vendor_boot` or UEFI chainload rollback works from Fastboot or recovery.
- [ ] Cut panel power (`BRI=0`) during unattended screen-off runs to avoid OLED burn-in, and enable thermal or charge bypass limits for soak tests.

## Phase 1: Early Bring-up (`Stage 0`)

- [ ] Bring up at least one early log path: UART, persistent `misc` ring buffer, Ethernet console, or ConfigFS `USB ACM` from [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) (`early-bringup`).
- [ ] Record boot chain details: bootloader handoff (`Android bootimg`, `edk2` UEFI, or `GRUB`/`EFI`), page size (`4 KiB` vs `16 KiB`), and kernel version.
- [ ] Verify `stage1-init` mounts base filesystems cleanly without touching host userdata.

## Phase 2: Kernel & OHOS IPC (`Stage 1`)

- [ ] For GKI targets, run [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) offline against the kernel Image, `.ko` modules, `KMI`, `KCFI`, `BTF`, and `DTBO` before flashing.
- [ ] Pull shared OHOS kernel drivers from [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) (`accesstokenid`, `ashmem`, `ion-compat`, LTS Kconfig fragments) instead of re-implementing them per SoC.
- [ ] Confirm `switch_root` enters OpenHarmony `init` and provides stable `hdc` or Ethernet SSH access.

## Phase 3: Display, Input & Mesa (`Stage 2`)

- [ ] Verify DRM/KMS atomic commit: CRTC/connector enumeration and live frames (`drm-query`, splash, or software desktop).
- [ ] Bring up touch or keyboard/touchpad input and USB/Wi-Fi/Ethernet networking.
- [ ] Hook [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) (`wsi-ohos/` + Vulkan ICD templates) for `Turnip`, `Freedreno`, `PowerVR` (`pvr` + Zink), `PanVK`, or `Venus`.

## Phase 4: `2+2` Onboarding & Public Graduation (`Stage 3-4`)

- [ ] Open a [Shared Module RFC](https://github.com/PaeoniaOS/.github/issues/new?template=shared_module_rfc.yml) before writing cross-silicon modules.
- [ ] Open a [New Device Intake](https://github.com/PaeoniaOS/.github/issues/new?template=new_device_intake.yml) issue in `PaeoniaOS/.github` with bring-up logs and maintainer handles to provision `2+2` repos.
- [ ] Preview and bootstrap the workspace:
  ```bash
  ./paeonia show <vendor>/<codename>
  ./paeonia init --device <vendor>/<codename> --layout standard --dry-run
  ```
- [ ] Add `devices/<vendor>/<codename>/device.yaml` and `capabilities.json` in [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) and validate with [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder).
- [ ] Clear public graduation gates:
  - Zero proprietary binaries in public trees (keep vendor firmware inside permanent-private `*-firmware`).
  - Zero keys, device PII, personal `/home/<user>/` paths, or internal closed build IDs.
  - DCO 1.1 sign-off (`git commit -s`) on every commit.
  - Export a clean zero-binary Git history and pass `reusable-hygiene-gate.yml@main` with `incubation_mode: false`.
  - For Stage 4 daily-driver targets: verify `SELinux Enforcing=1` (`neverallow == 0`), deep sleep, and repeated cold boots.
