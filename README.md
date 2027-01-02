<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a><br /><br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="260" alt="PaeoniaOS" />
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
  <a href="https://paeoniaos.com/guide/">Build &amp; Guide</a> |
  <a href="https://paeoniaos.com/porting/">Port a Device</a> |
  <a href="https://paeoniaos.com/devices/">Devices</a> |
  <a href="https://paeoniaos.com/reference/">Reference</a> |
  <a href="https://github.com/PaeoniaOS-Devices">PaeoniaOS-Devices</a>
</p>

PaeoniaOS is **not a standalone OS**; it provides open-source BSP adaptation, GKI 6.x verification, graphical recovery, and multi-SoC manifests with zero vendor firmware hosted (Route A: pure OSS `OpenHarmony` + `Mesa 3D`; Route B: local BYOF). Scope and compliance rules live in [`PaeoniaOS/.github/LEGAL.md`][legal].

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-light.svg" />
    <img src="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-light.svg" alt="PaeoniaOS Dual-Organization Ecosystem" width="100%" />
  </picture>
</p>

## Quickstart (`./paeonia`)

Python 3.11+ stdlib only; defaults to `--dry-run` and **public repositories only** (pass `--include-private` only with org member access):

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git && cd PaeoniaOS
./paeonia check-deps
./paeonia list-devices
./paeonia init --device xiaomi/dijun --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
./paeonia hygiene --target . --profile auto
```

<details>
<summary>Alternative: sync all public repositories with Google <code>repo</code></summary>

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

</details>

> **CI Scope**: Public CI runs org hygiene/DCO 1.1, `tests/test_paeonia_hub.py`, and offline `--dry-run` `./paeonia` smoke checks. It does **not** run live `--execute` clones, access private repos, or compile sub-repositories.

## Hardware Status

Authoritative SSOT: [`PaeoniaOS/devices/catalog/devices.json`][catalog-json] (generated [`PORTING-MATRIX.md`][matrix] and synced [`manifests/devices.toml`](manifests/devices.toml)).

| Device (`Codename`) | SoC | Stage | Highlight |
| :--- | :--- | :--- | :--- |
| Xiaomi 15S Pro (`dijun`) | `XRING O1` | `Stage 3` | Linux 6.18 LTS, 12 HALs, Day-0 `Enforcing=1` |
| Qingyun L420x (`qingyun-l420x`) | `Kirin 9000C` | `Stage 1` | Stock `5.10.97`, CPU/DRM live frames, SSH |

<details>
<summary>Community &amp; incubating 2+2 devices (see PORTING-MATRIX.md for live roster)</summary>

| Device (`Codename`) | SoC | Stage | Maintainer |
| :--- | :--- | :--- | :--- |
| Xiaomi Pad 7 Ultra (`jinghu`) | `XRING O1` | `Incubating` | `@wfqefwqf`, `@ayyy7128`, `@Lw5959` |
| Xiaomi Pad 7S Pro (`violin`) | `XRING O1` | `Incubating` | `@ChaYeWuu` |
| iPhone 6s / 6s Plus (`snowcastle`) | `Apple A9` | `Stage 1-2` | `@NanoTurtle1145` |
| OPPO R11s (`r11s`) | `SDM660` | `Incubating` | `@NanoTurtle1145` |
| OnePlus Pad 3 Pro (`opd2513`) | `SM8850` | `Incubating` | `@ljlVink` |
| Honor WIN (`aap-an00`) | `SM8850` | `Incubating` | `@Moss37` |
| Xiaomi 15 (`dada`) | `SM8750` | `Incubating` | `@Tiu000` |
| Xiaomi Pad 6S Pro (`sheng`) | `SM8550` | `Incubating` | `@Mark8924` |
| Huawei MatePad 11 (`dby-w09`) | `SM8250` | `Incubating` | `@UBC2008` |
| Xiaomi Pad 5 Pro (`elish`) | `SM8250-AC` | `Incubating` | `@Lw5959` |
| Redmi Note 10 Pro 5G (`chopin`) | `MT6891` | `Incubating` | `@Dream-s-Wang` |
| Moto G54 5G (`cancunf`) | `MT6855` | `Incubating` | `@Cookie222333` |
| Mi TV Master 77 (`tschick`) | `MT5895` | `Stage 0` | `@Hi-Jiajun` |

</details>

## Key Repositories

Public footprint: **16 dual-org public repos** (`PaeoniaOS`: 11, `PaeoniaOS-Devices`: 5) plus **6 personal companion repos** (`Hi-Jiajun/*`).

| Repository | License | Role |
| :--- | :--- | :--- |
| [`PaeoniaOS/core`][core] | `Apache-2.0` | Stage-1 boot, Sidecar IPC, GPU bridge, container |
| [`PaeoniaOS/builder`][builder] | `Apache-2.0` | Manifest validator, dry-run planner, `fs-tools` |
| [`PaeoniaOS/gki-sdk`][gki] | `MIT` | Pure-Python offline GKI 6.x ABI & DTBO checks |
| [`PaeoniaOS/recovery`][rec] | `Apache-2.0` | Cross-silicon LVGL recovery, Fastbootd, HDC |
| [`ohos-kernel-drivers`][kdrv] | `GPL-2.0-only` | `RFC scaffold` (no source code yet) |
| [`mesa-ohos`][mesa] | `MIT` | `RFC scaffold` (no source code yet) |
| [`PaeoniaOS/devices`][devs] | `Apache-2.0` | Declarative registry & active porting matrix |
| [`PaeoniaOS/plugin`][plug] | Per-plugin | Directory-isolated optional plugins (`cb1-hdr`) |
| [`PaeoniaOS/docs`][docs] | `CC-BY-4.0` | Bilingual VitePress portal (`paeoniaos.com`) |
| [`PaeoniaOS/.github`][org-gh] | `MIT` | Policies, dual-theme diagrams, shared CI gates |

## References & Credits

- Core upstreams: [OpenHarmony][ohos] ([GitCode][oh-git]), [Linux Kernel][linux] ([Docs][kdocs]), [AOSP][aosp], [Android GKI][gki-doc]
- Graphics & tooling: [Mesa 3D][mesa-u], [LVGL][lvgl], [`libhybris`][hybris], [Google `repo`][repo], [SPDX][spdx]
- Full 52-link catalog: [paeoniaos.com/community/references](https://paeoniaos.com/community/references) | [Acknowledgements](https://paeoniaos.com/community/acknowledgements#acknowledgements)

## Docs, Community & License

- Docs: [`paeoniaos.com`](https://paeoniaos.com/) | [`Documentation/ARCHITECTURE.md`](Documentation/ARCHITECTURE.md) | [`Documentation/PORTING-CHECKLIST.md`](Documentation/PORTING-CHECKLIST.md)
- Community: [Discussions][disc] | QQ Group `913205784` | [Device / RFC Intake][intake]
- Contributing & license: [`CONTRIBUTING.md`](https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.md) (DCO 1.1 `git commit -s`) | [`SECURITY.md`](https://github.com/PaeoniaOS/.github/blob/main/SECURITY.md) (`./paeonia` enforces strict device-ID, workspace-path, HTTPS-allowlist, and `--` Git option boundaries) | [Apache-2.0](LICENSE) ([`NOTICE`](NOTICE)). Independent open-source project, unaffiliated with any hardware vendor.

[legal]: https://github.com/PaeoniaOS/.github/blob/main/LEGAL.md
[catalog-json]: https://github.com/PaeoniaOS/devices/blob/main/catalog/devices.json
[matrix]: https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.md
[core]: https://github.com/PaeoniaOS/core
[builder]: https://github.com/PaeoniaOS/builder
[gki]: https://github.com/PaeoniaOS/gki-sdk
[rec]: https://github.com/PaeoniaOS/recovery
[kdrv]: https://github.com/PaeoniaOS/ohos-kernel-drivers
[mesa]: https://github.com/PaeoniaOS/mesa-ohos
[devs]: https://github.com/PaeoniaOS/devices
[plug]: https://github.com/PaeoniaOS/plugin
[docs]: https://github.com/PaeoniaOS/docs
[org-gh]: https://github.com/PaeoniaOS/.github
[ohos]: https://www.openharmony.cn/
[oh-git]: https://gitcode.com/openharmony
[linux]: https://www.kernel.org/
[kdocs]: https://docs.kernel.org/
[aosp]: https://source.android.com/
[gki-doc]: https://source.android.com/docs/core/architecture/kernel/generic-kernel-image
[mesa-u]: https://www.mesa3d.org/
[lvgl]: https://github.com/lvgl/lvgl
[hybris]: https://github.com/libhybris/libhybris
[repo]: https://gerrit.googlesource.com/git-repo
[spdx]: https://spdx.org/licenses/
[disc]: https://github.com/PaeoniaOS/PaeoniaOS/discussions
[intake]: https://github.com/PaeoniaOS/.github/issues/new/choose
