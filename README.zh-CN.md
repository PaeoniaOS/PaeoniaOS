<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong><br /><br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="260" alt="PaeoniaOS" />
  </picture>
</p>

<p align="center">
  <strong>面向非原生 ARM64 与 x86_64 硬件移植 HarmonyOS 与 OpenHarmony 的开源工程主仓</strong>
</p>

<p align="center">
  <a href="https://paeoniaos.com/zh/"><img alt="文档站" src="https://img.shields.io/badge/Docs-paeoniaos.com-D62846?logo=readthedocs&logoColor=white" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-23644C" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-GitHub-23644C?logo=github" /></a>
</p>

<p align="center">
  <a href="https://paeoniaos.com/zh/guide/">构建与上手</a> |
  <a href="https://paeoniaos.com/zh/porting/">移植设备</a> |
  <a href="https://paeoniaos.com/zh/devices/">设备支持</a> |
  <a href="https://paeoniaos.com/zh/reference/">技术参考</a> |
  <a href="https://github.com/PaeoniaOS-Devices">PaeoniaOS-Devices</a>
</p>

PaeoniaOS **并非独立操作系统**，而是面向非原生硬件的开源适配工程，提供 BSP 适配层、GKI 6.x 校验、图形恢复与多芯片清单，零闭源固件托管（支持路线 A 纯开源与路线 B 本地 BYOF）。定位与合规政策见 [`PaeoniaOS/.github/LEGAL.zh-CN.md`][legal]。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-zh-light.svg" />
    <img src="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-zh-light.svg" alt="PaeoniaOS 双组织生态全景图" width="100%" />
  </picture>
</p>

## 快速开始（`./paeonia`）

仅依赖 Python 3.11+ 标准库，默认 `--dry-run` 且**默认仅包含公开仓**（具备成员权限时再传 `--include-private`）：

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git && cd PaeoniaOS
./paeonia check-deps
./paeonia list-devices
./paeonia init --device xiaomi/dijun --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
./paeonia hygiene --target . --profile auto
```

<details>
<summary>或用 Google <code>repo</code> 同步全部公开仓库</summary>

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

</details>

> **CI 校验边界**：公开 CI 运行组织卫生/DCO 1.1、`tests/test_paeonia_hub.py` 与离线 `--dry-run` `./paeonia` 冒烟；**不**执行联网 `--execute` 克隆、私有仓拉取或子仓库编译。

## 硬件适配进展

单一权威数据源：[`PaeoniaOS/devices/catalog/devices.json`][catalog-json]（派生 [`PORTING-MATRIX.zh-CN.md`][matrix] 与同步清单 [`manifests/devices.toml`](manifests/devices.toml)）。

| 机型（代号） | 芯片平台 | 阶段 | 实机进展摘要 |
| :--- | :--- | :--- | :--- |
| 小米 15S Pro（`dijun`） | `XRING O1` | `Stage 3` | Linux 6.18 LTS、12 套 HAL、Day-0 `Enforcing=1` |
| 华为擎云 L420x（`qingyun-l420x`） | `Kirin 9000C` | `Stage 1` | 原厂 `5.10.97`、CPU/DRM 实时帧与 SSH |

<details>
<summary>社区与私有孵化 2+2 机型（实时名录见 PORTING-MATRIX.zh-CN.md）</summary>

| 机型（代号） | 芯片平台 | 阶段 | 维护者 |
| :--- | :--- | :--- | :--- |
| 小米平板 7 Ultra（`jinghu`） | `XRING O1` | `私有孵化` | `@wfqefwqf`、`@ayyy7128`、`@Lw5959` |
| 小米平板 7S Pro（`violin`） | `XRING O1` | `私有孵化` | `@ChaYeWuu` |
| iPhone 6s / 6s Plus（`snowcastle`） | `Apple A9` | `Stage 1-2` | `@NanoTurtle1145` |
| OPPO R11s（`r11s`） | `SDM660` | `私有孵化` | `@NanoTurtle1145` |
| 一加平板 3 Pro（`opd2513`） | `SM8850` | `私有孵化` | `@ljlVink` |
| 荣耀 WIN（`aap-an00`） | `SM8850` | `私有孵化` | `@Moss37` |
| 小米 15（`dada`） | `SM8750` | `私有孵化` | `@Tiu000` |
| 小米平板 6S Pro（`sheng`） | `SM8550` | `私有孵化` | `@Mark8924` |
| 华为 MatePad 11（`dby-w09`） | `SM8250` | `私有孵化` | `@UBC2008` |
| 小米平板 5 Pro（`elish`） | `SM8250-AC` | `私有孵化` | `@Lw5959` |
| 红米 Note 10 Pro 5G（`chopin`） | `MT6891` | `私有孵化` | `@Dream-s-Wang` |
| Moto G54 5G（`cancunf`） | `MT6855` | `私有孵化` | `@Cookie222333` |
| 小米电视大师 77（`tschick`） | `MT5895` | `Stage 0` | `@Hi-Jiajun` |

</details>

## 核心公开仓库

公开表面严格区分 **双组织 16 座公开仓**（`PaeoniaOS` 11 座、`PaeoniaOS-Devices` 5 座）与 **6 座个人伴生仓**（`Hi-Jiajun/*`）。

| 仓库 | 协议 | 职责说明 |
| :--- | :--- | :--- |
| [`PaeoniaOS/core`][core] | `Apache-2.0` | 第一阶段引导、Sidecar IPC、GPU 桥接、容器 |
| [`PaeoniaOS/builder`][builder] | `Apache-2.0` | 清单校验、干跑规划器、`fs-tools` |
| [`PaeoniaOS/gki-sdk`][gki] | `MIT` | 纯 Python 离线 GKI 6.x ABI 与 DTBO 校验 |
| [`PaeoniaOS/recovery`][rec] | `Apache-2.0` | 跨芯片 LVGL 恢复、Fastbootd 与 HDC |
| [`ohos-kernel-drivers`][kdrv] | `GPL-2.0-only` | `RFC 骨架`（源码待合入） |
| [`mesa-ohos`][mesa] | `MIT` | `RFC 骨架`（源码待合入） |
| [`PaeoniaOS/devices`][devs] | `Apache-2.0` | 声明式机型注册表与在研矩阵权威源 |
| [`PaeoniaOS/plugin`][plug] | 按插件独立 | 按目录隔离的可选扩展插件（`cb1-hdr`） |
| [`PaeoniaOS/docs`][docs] | `CC-BY-4.0` | 双语 VitePress 文档站（`paeoniaos.com/zh/`） |
| [`PaeoniaOS/.github`][org-gh] | `MIT` | 组织规范、架构图与共享 CI 门禁 |

## 参考资料与致谢

- 核心上游：[OpenHarmony][ohos]（[GitCode][oh-git]）、[Linux 内核][linux]（[文档][kdocs]）、[AOSP][aosp]、[Android GKI][gki-doc]
- 图形与工具：[Mesa 3D][mesa-u]、[LVGL][lvgl]、[`libhybris`][hybris]、[Google `repo`][repo]、[SPDX][spdx]
- 完整 52 条上游目录：[paeoniaos.com/zh/community/references](https://paeoniaos.com/zh/community/references) | [开源致谢](https://paeoniaos.com/zh/community/acknowledgements#acknowledgements)

## 文档、社区与协议

- 文档：[`paeoniaos.com/zh/`](https://paeoniaos.com/zh/) | [`Documentation/ARCHITECTURE.zh-CN.md`](Documentation/ARCHITECTURE.zh-CN.md) | [`Documentation/PORTING-CHECKLIST.zh-CN.md`](Documentation/PORTING-CHECKLIST.zh-CN.md)
- 社区：[Discussions][disc] | QQ 群 `913205784` | [新机型接入 / RFC][intake]
- 贡献与协议：[`CONTRIBUTING.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.zh-CN.md)（DCO 1.1 `git commit -s`）| [`SECURITY.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/SECURITY.zh-CN.md)（`./paeonia` 强制执行设备 ID、工作区路径边界、HTTPS 仓白名单与 `--` Git 参数终结符防御）| [Apache-2.0](LICENSE)（[`NOTICE`](NOTICE)）。独立开源项目，与任何硬件厂商无隶属关系。

[legal]: https://github.com/PaeoniaOS/.github/blob/main/LEGAL.zh-CN.md
[catalog-json]: https://github.com/PaeoniaOS/devices/blob/main/catalog/devices.json
[matrix]: https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.zh-CN.md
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
