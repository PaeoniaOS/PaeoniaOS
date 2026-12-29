**English** | [简体中文](CONTRIBUTING.zh-CN.md)

# Contributing to PaeoniaOS/PaeoniaOS

Every contribution to `PaeoniaOS` and `PaeoniaOS-Devices` requires DCO 1.1 sign-off and must pass public repository hygiene checks.

## DCO 1.1 Sign-off

Sign every commit with `git commit -s` ([DCO 1.1](https://developercertificate.org/)):

```bash
git config user.name "YourGitHubHandle"
git config user.email "<ID>+YourGitHubHandle@users.noreply.github.com"
git commit -s -m "docs(manifest): register new silicon entry"
```

Commit messages must end with:

```text
Signed-off-by: YourGitHubHandle <<ID>+YourGitHubHandle@users.noreply.github.com>
```

## Local Checks

Before opening a PR that touches `manifests/`, `scripts/`, or `Documentation/`, run:

```bash
python3 -B -m unittest discover -s tests -v
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
```

## Documentation & Cross-Repo Sync on Push / PR

Pushing changes or opening a PR that modifies `./paeonia` CLI behavior, `manifests/`, milestone status, or device/BSP/kernel availability is not considered complete until linked documentation is synchronized:

- **In-repo bilingual READMEs & docs**: Update `README.md`, `README.zh-CN.md`, and relevant `Documentation/*.md` files in the same PR whenever CLI flags, manifest schemas/entries, or workspace layouts change.
- **Cross-repo sync**: Keep `manifests/devices.toml` and `README*.md` aligned with [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) (bilingual device/guide pages and `docs/public/llms.txt`), [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) (`PORTING-MATRIX*.md` and `device.yaml`), organization `profile/README*.md` ([`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) / [`PaeoniaOS-Devices/.github`](https://github.com/PaeoniaOS-Devices/.github)), and sibling public `*-bsp` / `*-kernel` repositories.
- **Private repo formatting & `Draft` PR rule**: Reference private repositories (`*-overlay`, `*-firmware`, `*-dev`, `qualcomm-common`) in inline code only with zero 404 external links. Keep PRs as `Draft` until local verification and linked documentation updates are finished.

## Hygiene & Repository Routing

- No `.so`, `.ko`, `.img`, `.erofs`, `.hap`, `.apk`, `.ta`, `.bin`, `.fw`, `.dtb`, `.dtbo`, `.aml`, `.o`, `.a`, `.pyc`, `.ttf`, `.otf`, `.sdf`, or raster images (`assets/` holds vector SVGs only).
- Strip serial numbers, IMEI, real MAC addresses, private keys, personal `/home/<username>/` paths, and internal closed build IDs.
- Send changes to the owning repo:
  - Cross-silicon runtime -> [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) (`Apache-2.0`)
  - Build CLI, schema, BYOF planner, `fs-tools` -> [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) (`Apache-2.0`)
  - GKI 6.x ABI/KMI/KCFI/BTF/DTBO tools -> [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) (`MIT`)
  - Graphical recovery (`PaeoniaOS Recovery`) -> [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) (`Apache-2.0`)
  - Shared OHOS kernel drivers & configs -> [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) (`GPL-2.0-only`)
  - Mesa 3D OpenHarmony WSI & GPU recipes -> [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) (`MIT`)
  - Device registry & porting matrix -> [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) (`Apache-2.0`)
  - Standalone multi-license plugins -> [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin)
  - Documentation site -> [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) (`CC-BY-4.0`)
  - SoC BSP/kernel & device `2+2` repos -> [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices)

Organization policies: [`PaeoniaOS/.github/CONTRIBUTING.md`](https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.md) and [`PaeoniaOS/.github/LEGAL.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.md).
