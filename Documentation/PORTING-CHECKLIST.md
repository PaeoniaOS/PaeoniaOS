**English** | [简体中文](PORTING-CHECKLIST.zh-CN.md)

# One-Page Silicon & Device Porting Checklist

A concise engineering checklist from Day-0 hardware safety to `2+2` workspace onboarding and Stage 3+ public graduation. For formal stage definitions, see [`DEVICE-GUIDELINES.md`](https://github.com/PaeoniaOS/.github/blob/main/DEVICE-GUIDELINES.md).

---

## Phase 0: Pre-Flight Hardware Safety (Do Not Skip)

- [ ] **Read-only calibration/modem partitions**: Verify `persist`, `modem`, `nv`, and factory calibration partitions mount `ro,norecovery` before userland starts.
- [ ] **Verified rollback image**: Confirm stock `boot`/`init_boot`/`vendor_boot` or UEFI chainload rollback works cleanly from Fastboot / recovery.
- [ ] **OLED & battery protection**: Ensure panel power-off (`BRI=0`) on unattended screen-off runs and enable thermal/charge bypass limits during soak tests.

---

## Phase 1: Day-1 Early Bring-up (`Stage 0`)

- [ ] **Capture first-second logs**: Bring up at least one early log sink — UART console, persistent `misc` ring buffer, Ethernet console, or ConfigFS `USB ACM` via [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) (`early-bringup`).
- [ ] **Document boot chain**: Record exact bootloader handoff (`Android bootimg`, `edk2` UEFI, or desktop `GRUB`/`EFI`), page size (`4 KiB` vs `16 KiB`), and stock kernel baseline.
- [ ] **Verify clean PID1 handoff**: Confirm early `stage1-init` mounts minimal filesystems without corrupting host userdata.

---

## Phase 2: Kernel Verification & OHOS IPC (`Stage 1`)

- [ ] **Run offline GKI/ABI preflight (for GKI targets)**: Run [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) checks on kernel Image, `.ko` modules, `KMI`, `KCFI`, `BTF`, and `DTBO` before flashing to prevent bootloops.
- [ ] **Integrate shared OHOS kernel drivers**: Reuse [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) (`accesstokenid`, `ashmem`, `ion-compat`, and LTS Kconfig fragments) instead of re-implementing them per SoC.
- [ ] **Expose stable shell / `hdc`**: Verify `switch_root` reaches OpenHarmony `init` and provides reliable `hdc` or Ethernet SSH access.

---

## Phase 3: Display, Input & Mesa Graphics (`Stage 2`)

- [ ] **Verify DRM/KMS atomic commit**: Confirm CRTC/connector enumeration and live framebuffer output (`drm-query` / software splash / CPU desktop).
- [ ] **Bring up input & networking**: Verify touch or keyboard/touchpad input events and stable USB/Wi-Fi/Ethernet connectivity.
- [ ] **Hook into `PaeoniaOS/mesa-ohos`**: Reuse [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) (`wsi-ohos/` + Vulkan ICD templates) for `Turnip`, `Freedreno`, `PowerVR` (`pvr` + Zink), `PanVK`, or `Venus` acceleration.

---

## Phase 4: `2+2` Onboarding, Reuse & Public Graduation (`Stage 3-4`)

- [ ] **Claim shared modules early**: Before writing cross-silicon code, open a [Shared Module Claim / RFC](https://github.com/PaeoniaOS/.github/issues/new?template=shared_module_rfc.yml) to avoid duplicate effort.
- [ ] **Request `2+2` repository provisioning**: Open a [New Device Intake](https://github.com/PaeoniaOS/.github/issues/new?template=new_device_intake.yml) issue in `PaeoniaOS/.github` with hardware logs and maintainer handles.
- [ ] **Bootstrap your local workspace**:
  ```bash
  ./paeonia show <vendor>/<codename>
  ./paeonia init --device <vendor>/<codename> --layout standard --dry-run
  ```
- [ ] **Register declarative device manifest**: Add `devices/<vendor>/<codename>/device.yaml` and `capabilities.json` in [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) and validate with [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder).
- [ ] **Pass strict public hygiene before graduation**:
  - Zero proprietary binaries (keep vendor firmware strictly inside permanent-private `*-firmware`).
  - Zero secrets, device PII, personal workstation `/home/<user>/` paths, or internal closed build IDs.
  - All commits signed with DCO 1.1 (`git commit -s`).
  - Export a clean zero-binary Git history and verify `reusable-hygiene-gate.yml@main` passes with `incubation_mode: false`.
  - For Stage 4 daily-driver readiness, verify `SELinux Enforcing=1` (`neverallow == 0`), deep sleep stability, and repeated cold boots.
