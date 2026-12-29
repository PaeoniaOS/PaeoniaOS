**English** | [简体中文](CONTRIBUTING.zh-CN.md)

# Contributing to PaeoniaOS/PaeoniaOS

`PaeoniaOS/PaeoniaOS` is the flagship navigation, declarative manifest, and multi-SoC workspace entry repository for the PaeoniaOS community. Every contribution across `PaeoniaOS` and `PaeoniaOS-Devices` follows the DCO sign-off and compliance rules below.

---

## 1. Developer Certificate of Origin (DCO 1.1)

Every commit must be signed off under [DCO 1.1](https://developercertificate.org/) using `git commit -s`:

```bash
git config user.name "YourGitHubHandle"
git config user.email "<ID>+YourGitHubHandle@users.noreply.github.com"
git commit -s -m "docs(manifest): register new silicon entry"
```

Every commit message must end with:

```text
Signed-off-by: YourGitHubHandle <<ID>+YourGitHubHandle@users.noreply.github.com>
```

---

## 2. Local Verification Before Opening a PR

Run the full unit test suite and CLI smoke checks locally before submitting changes to `manifests/`, `scripts/`, or `Documentation/`:

```bash
python3 -B -m unittest discover -s tests -v
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
```

---

## 3. Pre-PR Hygiene & Repository Routing

1. **Zero Proprietary Binaries or Fonts**: Never commit `.so`, `.ko`, `.img`, `.erofs`, `.hap`, `.apk`, `.ta`, `.bin`, `.fw`, `.dtb`, `.dtbo`, `.aml`, `.o`, `.a`, `.pyc`, `.ttf`, `.otf`, `.sdf`, or raster images into this repository (`assets/` holds pure-vector SVGs only).
2. **Zero Secrets, PII, or Personal Workstation Paths**: Strip serial numbers, IMEI, real MAC addresses, private keys, and personal `/home/<username>/` paths.
3. **Zero Internal Build Identifiers**: Keep public documentation focused on open-source engineering stages, mainline/GKI kernel versions, and reproducible open tooling.
4. **Route Code to the Right Repository (Zero Duplication)**:
   - Cross-silicon C/C++/ArkTS runtime -> [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) (`Apache-2.0`)
   - Build CLI, JSON Schema, BYOF planner, `fs-tools` -> [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) (`Apache-2.0`)
   - Pure-Python GKI 6.x ABI/KMI/KCFI/BTF/DTBO tools -> [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) (`MIT`)
   - Cross-silicon graphical recovery engine -> [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) (`Apache-2.0`)
   - Cross-silicon OHOS kernel drivers & configs -> [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) (`GPL-2.0-only`)
   - Cross-silicon Mesa 3D OpenHarmony WSI & GPU recipes -> [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) (`MIT`)
   - Authoritative device registry & porting matrix -> [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) (`Apache-2.0`)
   - Optional standalone multi-license plugins -> [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin)
   - Bilingual VitePress documentation portal -> [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) (`CC-BY-4.0`)
   - Silicon-specific BSP/kernel & per-device `2+2` repos -> [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices)

See [`PaeoniaOS/.github/CONTRIBUTING.md`](https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.md) and [`PaeoniaOS/.github/LEGAL.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.md) for the complete organization governance and compliance policy.
