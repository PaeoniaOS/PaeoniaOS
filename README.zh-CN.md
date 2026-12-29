<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong><br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="280" alt="PaeoniaOS" />
  </picture><br />
  <a href="https://paeoniaos.com/zh/"><img alt="文档站" src="https://img.shields.io/badge/Docs-paeoniaos.com-D62846?logo=readthedocs&logoColor=white" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-23644C" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-GitHub-23644C?logo=github" /></a>
</p>

# PaeoniaOS

面向非原生 ARM64 与 x86_64 硬件移植 **HarmonyOS 与 OpenHarmony** 的开源工程集合，包含跨芯片硬件适配层（BSP）、主线与 GKI 内核工具、图形恢复引擎及多芯片工作区清单。

PaeoniaOS 不是独立操作系统或发行版。仓库里不放厂商闭源固件或商业系统镜像，构建支持纯开源 `OpenHarmony` + `Mesa 3D`（路线 A）以及基于本人已解锁设备分区的本地 BYOF 合成（路线 B），合规边界见 [`LEGAL.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.zh-CN.md)。

## 硬件适配进展

以下列出当前 9 个芯片系、13 台在研机型的实机进展（机器可读清单见 [`manifests/devices.toml`](manifests/devices.toml)，全员矩阵见 [`PaeoniaOS/devices/PORTING-MATRIX.zh-CN.md`](https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.zh-CN.md)）。`PaeoniaOS-Devices` 下的私有孵化仓向 `team-all-porters` 开放只读（`triage`），经零二进制干净历史导出后再公开；`*-firmware` 仓库永久私有。

| 机型（代号） | 芯片 | 当前进展 | 维护者 |
| :--- | :--- | :--- | :--- |
| 小米 15S Pro（`xiaomi/dijun`） | `XRING O1` | Stage 3：真机硬件适配进行中；已验 Day-0 `SELinux Enforcing=1`（`neverallow == 0`）；Linux 6.18 补丁栈与 12 套 HAL 子系统已公开 | `@Hi-Jiajun` |
| 小米平板 7 Ultra（`xiaomi/jinghu`） | `XRING O1` | 私有孵化：Slot-A 真机已验离电启动、`3200x2136@120Hz` SceneBoard 桌面、`120Hz` Goodix GT7997F THP 触控、`hdcd` 与持久化 `o80_data_a`；Wi-Fi、八扬声器音频与 Enforcing 待适配 | `@wfqefwqf`、`@ayyy7128`、`@Lw5959` |
| 华为擎云 L420x（`huawei/qingyun-l420x`） | `Kirin 9000C` | Stage 1：未改原厂桌面内核可启动并输出 CPU/DRM 画面（`drm-query`、开机画面、软件桌面），以太网 SSH 可用；原生 OHOS 桌面卡在 `SA10`，GPU/HVGR 未启动 | `@echx9` |
| Apple iPhone 6s / 6s Plus（`apple/snowcastle`） | `Apple A9` | Stage 1-2：16 KiB 页主线 Linux 真机点亮 OHOS 桌面，实验性 Mesa PowerVR（`pvr` + Zink）Vulkan 进行中 | `@NanoTurtle1145` |
| OPPO R11s（`oppo/r11s`） | `SDM660` | 私有孵化：主线 Linux + `edk2-msm` UEFI 底座就绪，OHOS 适配与 Mesa Freedreno `FD5xx` 进行中 | `@NanoTurtle1145` |
| 小米平板 7S Pro 12.5（`xiaomi/violin`） | `XRING O1` | 私有孵化：`2+2` 工作区就绪（共享公开 `xiaomi-xring-o1-{bsp,kernel}`） | `@ChaYeWuu` |
| 华为 MatePad Air 2024 柔光版（`huawei/bky-w20n`） | `Kirin T90` | 私有孵化：`2+2` 工作区就绪（共享公开 `hisilicon-charlotte-{bsp,kernel}`） | `@ljlVink`、`@Hi-Jiajun` |
| 一加平板 3 Pro（`oneplus/opd2513`） | `SM8850` | 私有孵化：`2+2` 工作区就绪，共享 `qualcomm-common` | `@ljlVink` |
| 荣耀 WIN（`honor/aap-an00`） | `SM8850` | 私有孵化：`2+2` 工作区就绪，共享 `qualcomm-common` | `@Moss37` |
| 小米平板 6S Pro 12.4（`xiaomi/sheng`） | `SM8550` | 私有孵化：`2+2` 工作区就绪，共享 `qualcomm-common` | `@Mark8924` |
| 华为 MatePad 11（`huawei/dby-w09`） | `SM8250` | 私有孵化：`2+2` 工作区就绪，共享 `qualcomm-common` | `@UBC2008` |
| 小米平板 5 Pro（`xiaomi/elish`） | `SM8250-AC` | 私有孵化：`2+2` 工作区就绪，共享 `qualcomm-common` | `@Lw5959` |
| 摩托罗拉 Moto G54 5G（`motorola/cancunf`） | `MT6855` | 私有孵化：`2+2` 工作区就绪 | `@Cookie222333` |

## 拉取代码

`./paeonia` 仅依赖 Python 3.11+ 标准库（默认 `--dry-run` 只打印计划）：

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git && cd PaeoniaOS
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
```

也可用 Google `repo` 同步全部公开仓库：

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

## 仓库

| 仓库 | 协议 | 说明 |
| :--- | :--- | :--- |
| [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) | `Apache-2.0` | 跨芯片 `early-bringup`、`sidecar-runtime`、`hybris-bridge`、`device-parts` 与容器运行态 |
| [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) | `Apache-2.0` | `device.yaml` Schema、路线 A/B BYOF 规划器、EROFS 工具与 `hotbind` 夹具 |
| [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) | `MIT` | 纯 Python 离线 GKI 6.x ABI/KMI/KCFI/BTF/DTBO 校验工具 |
| [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) | `Apache-2.0` | 跨芯片图形恢复引擎（`LVGL`、`Fastbootd`、`HDC Sideload`） |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only` | 跨芯片 OHOS 通用内核驱动（`accesstokenid`、`ashmem`、`ion-compat`）与 LTS Kconfig |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT` | OpenHarmony Mesa WSI、Vulkan ICD 模板与 `Turnip`/`Freedreno`/`PowerVR`/`PanVK`/`Venus` 配方 |
| [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) | `Apache-2.0` | 机型档案索引（`devices/<厂商>/<代号>/`）与 `PORTING-MATRIX.zh-CN.md` |
| [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin) | 按插件独立 | 可选独立插件，按子目录隔离协议 |
| [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) | `CC-BY-4.0` | 双语 VitePress 文档站，线上地址 [`paeoniaos.com/zh/`](https://paeoniaos.com/zh/) |
| [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) | `MIT` | 组织首页、合规与机型规范、Issue 模板及跨仓 CI 门禁 |

具体芯片与机型仓库放在 [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices)，采用 `2+2` 分层：芯片级 `<厂商>-<芯片>-bsp`（`Apache-2.0`）+ `<厂商>-<芯片>-kernel`（`GPL-2.0-only`），加单机 `<品牌>-<代号>-overlay`（`Apache-2.0`）+ 永久私有 `<品牌>-<代号>-firmware`。高通机型共用 [`qualcomm-common`](https://github.com/PaeoniaOS-Devices/qualcomm-common)。

## 文档与社区

- 架构与开荒清单：[`Documentation/ARCHITECTURE.zh-CN.md`](Documentation/ARCHITECTURE.zh-CN.md) | [`Documentation/PORTING-CHECKLIST.zh-CN.md`](Documentation/PORTING-CHECKLIST.zh-CN.md) | [`paeoniaos.com/zh/`](https://paeoniaos.com/zh/)
- 讨论与登记：[Discussions](https://github.com/PaeoniaOS/PaeoniaOS/discussions) | QQ 群 `913205784` | [新机型接入 / 公共模块认领](https://github.com/PaeoniaOS/.github/issues/new/choose)
- 贡献与安全：[`CONTRIBUTING.zh-CN.md`](CONTRIBUTING.zh-CN.md)（提交需带 DCO 1.1 `git commit -s`）| [`SECURITY.zh-CN.md`](SECURITY.zh-CN.md)
- 协议：[Apache-2.0](LICENSE)（见 [`NOTICE`](NOTICE)）。PaeoniaOS 为独立开源项目，与华为、开放原子开源基金会、小米、高通、联发科、Apple 或任何硬件厂商无隶属关系。
