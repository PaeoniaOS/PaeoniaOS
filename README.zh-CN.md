<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong><br /><br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="280" alt="PaeoniaOS" />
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
  <a href="https://paeoniaos.com/zh/">官方文档站</a> |
  <a href="Documentation/ARCHITECTURE.zh-CN.md">系统架构</a> |
  <a href="Documentation/PORTING-CHECKLIST.zh-CN.md">移植清单</a> |
  <a href="https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.zh-CN.md">在研矩阵</a> |
  <a href="https://github.com/PaeoniaOS-Devices">PaeoniaOS-Devices</a>
</p>

> [!NOTE]
> PaeoniaOS **并非独立操作系统**或发行版，不开发新操作系统。本社区提供跨芯片硬件适配层（BSP）、主线与 GKI 内核工具、图形恢复环境（PaeoniaOS Recovery）以及多芯片工作区清单，不托管任何厂商闭源固件或商业镜像；构建支持 **路线 A（纯开源）**（`OpenHarmony` + `Mesa 3D`）与 **路线 B（本地 BYOF）**（基于本人已解锁设备本地只读分区合成）。详见 [`PaeoniaOS/.github/LEGAL.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.zh-CN.md)。

## 双组织 16 座公开仓与 6 座个人伴生仓生态全景

公开表面严格区分 **双组织 16 座公开仓**（[`PaeoniaOS`](https://github.com/PaeoniaOS) `11` 座 + [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) `5` 座）与维护者个人账号下的 **6 座伴生仓**（`Hi-Jiajun` 维护的 `xiaomi-xring-o1-{kernel-modules,user-drivers,firmware}`、`xiaomi-dijun-devicetree`、`OmniSU`、`mt6639-wifi7-dijun`）。其中 `PaeoniaOS/ohos-kernel-drivers` 与 `PaeoniaOS/mesa-ohos` 当前状态为 **RFC 与目录骨架（源码待合入）**。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-zh-light.svg" />
    <img src="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/ecosystem-map-zh-light.svg" alt="PaeoniaOS 双组织 22 仓生态全景图" width="100%" />
  </picture>
</p>

## 拉取代码与初始化工作区

`./paeonia` 是 PaeoniaOS 唯一统一的多仓库拉取与工作区引导入口，仅依赖 Python 3.11+ 标准库，默认以 `--dry-run` 只打印计划且**默认仅拉取公开仓**（仅在具备成员权限时附加 `--include-private` 纳入私有仓）：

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
<summary>也可用 Google <code>repo</code> 一次拉取全部公开仓库</summary>

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

</details>

## `2+2` 芯片与机型分层架构

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/porting-2plus2-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/porting-2plus2-zh-light.svg" />
    <img src="https://raw.githubusercontent.com/PaeoniaOS/.github/main/brand/diagrams/porting-2plus2-zh-light.svg" alt="PaeoniaOS 2+2 移植架构与工作区同步流程" width="100%" />
  </picture>
</p>

## 硬件适配进展（10 芯片平台 / 14 机型）

机器可读清单维护在 [`manifests/devices.toml`](manifests/devices.toml)，全员矩阵见 [`PaeoniaOS/devices/PORTING-MATRIX.zh-CN.md`](https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.zh-CN.md)。`PaeoniaOS-Devices` 下的私有孵化仓向 `team-all-porters` 开放只读互看，经零二进制干净历史导出后再公开；`*-firmware` 仓库永久私有。

| 机型 | 芯片平台 | 阶段 | 当前真机进展 | 维护者 |
| :--- | :--- | :--- | :--- | :--- |
| 小米 15S Pro（`xiaomi/dijun`） | `XRING O1` | Stage 3 | Linux 6.18 补丁栈与 12 套 HAL 已公开，真机验证 Day-0 `SELinux Enforcing=1`。 | `@Hi-Jiajun` |
| 华为 MatePad Air 2024 柔光版（`huawei/bky-w20n`） | `Kirin T90` | Stage 3 | `6.18.67-lts` Fix 4-P2（`sdd87` `NO-GO`，`tmpfs`）+ `5.10.43 #20` H1-B2 TEEOS；原生 `SLG .130` V2.5 `Enforcing=1`。 | `@ljlVink`、`@Hi-Jiajun` |
| 小米平板 7 Ultra（`xiaomi/jinghu`） | `XRING O1` | 私有孵化 | Slot-A 真机已验离电启动、`3200x2136@120Hz` 桌面、120Hz 触控与 `hdcd`。 | `@wfqefwqf`、`@ayyy7128`、`@Lw5959` |
| 华为擎云 L420x（`huawei/qingyun-l420x`） | `Kirin 9000C` | Stage 1 | 原厂内核已输出 CPU/DRM 画面并通以太网 SSH，原生 OHOS 桌面受阻于 `SA10`。 | `@echx9` |
| Apple iPhone 6s / 6s Plus（`apple/snowcastle`） | `Apple A9` | Stage 1-2 | 16 KiB 页主线 Linux 真机点亮 OHOS 桌面，并推进实验性 Mesa PowerVR Vulkan。 | `@NanoTurtle1145` |
| OPPO R11s（`oppo/r11s`） | `SDM660` | 私有孵化 | 主线 Linux 与 `edk2-msm` UEFI 已就绪，正推进 Mesa Freedreno `FD5xx` 适配。 | `@NanoTurtle1145` |

<details>
<summary>查看其余 8 款私有孵化中的 2+2 机型</summary>

| 机型 | 芯片平台 | 共享芯片仓 / 复用池 | 维护者 |
| :--- | :--- | :--- | :--- |
| 小米平板 7S Pro 12.5（`xiaomi/violin`） | `XRING O1` | 公开 `xiaomi-xring-o1-{bsp,kernel}` | `@ChaYeWuu` |
| 一加平板 3 Pro（`oneplus/opd2513`） | `SM8850` | 私有 `qualcomm-common` | `@ljlVink` |
| 荣耀 WIN（`honor/aap-an00`） | `SM8850` | 私有 `qualcomm-common` | `@Moss37` |
| 小米平板 6S Pro 12.4（`xiaomi/sheng`） | `SM8550` | 私有 `qualcomm-common` | `@Mark8924` |
| 华为 MatePad 11（`huawei/dby-w09`） | `SM8250` | 私有 `qualcomm-common` | `@UBC2008` |
| 小米平板 5 Pro（`xiaomi/elish`） | `SM8250-AC` | 私有 `qualcomm-common` | `@Lw5959` |
| 摩托罗拉 Moto G54 5G（`motorola/cancunf`） | `MT6855` | 私有 `mediatek-mt6855-{bsp,kernel}` | `@Cookie222333` |
| 小米电视大师 77 英寸 OLED（`xiaomi/tschick` / `L77M7-Z1`） | `MT5895` | 私有 `mediatek-mt5895-{bsp,kernel}`（TV / Stage 0 / Linux 6.18 LTS / PanVK） | `@Hi-Jiajun` |

</details>

## 核心公开仓库

| 仓库 | 协议 | 职责说明 |
| :--- | :--- | :--- |
| [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) | `Apache-2.0` | 跨芯片 Stage-1 启动路由、Bionic Sidecar、GPU 跨 ABI 桥接层、Android 容器运行时与设备扩展。 |
| [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) | `Apache-2.0` | `device.yaml` Schema、路线 A/B BYOF 规划器、16 核 EROFS 工具与 `MS_BIND` 热挂载调试工具。 |
| [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) | `MIT` | 纯 Python 离线 Linux GKI 6.x ABI、KMI、KCFI、BTF 与 DTBO 校验工具。 |
| [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) | `Apache-2.0` | 跨芯片图形恢复环境（PaeoniaOS Recovery），内置 LVGL、Fastbootd 与 HDC Sideload。 |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only` | **RFC 与目录骨架（源码待合入）**：规划承载跨芯片 OHOS 通用内核驱动与 LTS Kconfig。 |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT` | **RFC 与目录骨架（源码待合入）**：规划承载 OpenHarmony Mesa 3D WSI、Vulkan ICD 模板与开源 GPU 配方。 |
| [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) | `Apache-2.0` | 声明式机型档案索引与在研矩阵权威源。 |
| [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin) | 按插件独立 | 按插件目录独立隔离的可选扩展插件（不与核心层静态链接）。 |
| [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) | `CC-BY-4.0` | 双语 VitePress 文档站源码，托管于 [`paeoniaos.com/zh/`](https://paeoniaos.com/zh/)。 |
| [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) | `MIT` | 组织规范、明暗双主题架构图、Issue 模板与跨仓 CI 门禁。 |

## 参考资料与致谢

- 核心上游平台：[OpenHarmony 官网](https://www.openharmony.cn/)（[GitCode](https://gitcode.com/openharmony)）、[Linux 内核](https://www.kernel.org/)（[官方文档](https://docs.kernel.org/)）、[AOSP](https://source.android.com/) 与 [Android GKI](https://source.android.com/docs/core/architecture/kernel/generic-kernel-image)
- 图形栈、界面与多仓工具：[Mesa 3D](https://www.mesa3d.org/)、[LVGL](https://github.com/lvgl/lvgl)、[`libhybris`](https://github.com/libhybris/libhybris)、[Google `repo`](https://gerrit.googlesource.com/git-repo) 与 [SPDX 协议清单](https://spdx.org/licenses/)
- 完整 52 条上游参考与致谢目录：[paeoniaos.com/zh/community/references](https://paeoniaos.com/zh/community/references) 与 [开源致谢](https://paeoniaos.com/zh/community/acknowledgements#acknowledgements)

## 文档与社区

- 架构与开荒清单：[`Documentation/ARCHITECTURE.zh-CN.md`](Documentation/ARCHITECTURE.zh-CN.md) | [`Documentation/PORTING-CHECKLIST.zh-CN.md`](Documentation/PORTING-CHECKLIST.zh-CN.md) | [`paeoniaos.com/zh/`](https://paeoniaos.com/zh/)
- 讨论与登记：[Discussions](https://github.com/PaeoniaOS/PaeoniaOS/discussions) | QQ 群 `913205784` | [新机型接入 / 公共模块认领](https://github.com/PaeoniaOS/.github/issues/new/choose)
- 贡献与安全：[`CONTRIBUTING.zh-CN.md`](CONTRIBUTING.zh-CN.md)（提交须带 DCO 1.1 `git commit -s`）| [`SECURITY.zh-CN.md`](SECURITY.zh-CN.md)
- 开源协议：[Apache-2.0](LICENSE)（见 [`NOTICE`](NOTICE)）。PaeoniaOS 为独立开源项目，与华为、开放原子开源基金会、小米、高通、联发科、Apple 或任何硬件厂商无隶属关系。
