<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg" />
    <img src="assets/logo-light.svg" width="300" alt="PaeoniaOS" />
  </picture>
</p>

<p align="center">
  <strong>把鸿蒙带到更多设备</strong>
</p>

<p align="center">
  <a href="https://paeoniaos.com/zh/"><img alt="文档站: paeoniaos.com" src="https://img.shields.io/badge/Docs-paeoniaos.com-D62846?logo=readthedocs&logoColor=white" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/PaeoniaOS/PaeoniaOS/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-23644C" /></a>
  <a href="#硬件适配与工程状态"><img alt="活跃矩阵: 9 SoCs | 13 Devices" src="https://img.shields.io/badge/Active_Matrix-9_SoCs_%7C_13_Devices-AD1D38" /></a>
  <a href="https://github.com/PaeoniaOS/PaeoniaOS/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-Join-23644C?logo=github" /></a>
</p>

# PaeoniaOS

**PaeoniaOS** 是项目的官方公开旗舰总仓、声明式清单索引与跨芯片工作区引导入口，致力于通过开源硬件适配层（BSP）、主线与 GKI 内核工具链、跨芯片图形恢复引擎及公共驱动复用池，将 **HarmonyOS 与 OpenHarmony** 带到更多非原生 ARM64 与 x86_64 硬件。

> **项目定位与开源合规说明**：**PaeoniaOS 并非独立操作系统或新发行版。** 整个 `PaeoniaOS` 与 `PaeoniaOS-Devices` 社区 **100% 零闭源固件、零原厂二进制、零商业预编译系统镜像托管**。社区支持两条严格合规的构建路线：
> - **路线 A（`ohos-oss` 纯开源基座）**：完全基于上游开源 `OpenHarmony`（`Apache-2.0`），结合开源 `Mesa 3D` 图形驱动（`Turnip`、`Freedreno`、`PowerVR`、`PanVK`、`Venus`）与社区内核补丁构建。
> - **路线 B（`hmos-donor` / BYOF 本地自有固件合成）**：由设备持有人在本地电脑读取本人自有已解锁设备的只读分区（**Bring Your Own Firmware**），与 PaeoniaOS 开源适配层本地合成。
>
> 完整开源合规准则与非官方隶属声明请参阅 [`LEGAL.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.zh-CN.md)。

---

## 硬件适配与工程状态

在 PaeoniaOS 工程体系中，「真机深度验证」「Stage 1-2 点亮推进」「`2+2` 私有孵化就绪」与「宿主单测通过」是严格区分的四类状态，绝不虚标未实测硬件能力。全部 **9 大芯片系 / 13 台活跃在研设备**均由机器可读清单 [`manifests/devices.toml`](manifests/devices.toml) 统一索引，并与 [`PaeoniaOS/devices/PORTING-MATRIX.zh-CN.md`](https://github.com/PaeoniaOS/devices/blob/main/PORTING-MATRIX.zh-CN.md) 保持同步：

### 1. 真机深度验证（`Stage 3`）

| 机型（代号） | 芯片平台 | 形态 | 工程进展与验证状态 | 硅片团队与公开仓库 |
| :--- | :--- | :---: | :--- | :--- |
| **小米 15S Pro**（`xiaomi/dijun`） | 小米玄戒 `XRING O1` | `phone` | **Stage 3**：真机硬件深度适配推进中；已验证 Day-0 `SELinux Enforcing=1`（`neverallow == 0`）；Linux 6.18 补丁栈与 12 套共享 HAL 子系统已公开 | `team-xiaomi-xring-o1`（`@Hi-Jiajun`）<br>[`xiaomi-xring-o1-bsp`](https://github.com/PaeoniaOS-Devices/xiaomi-xring-o1-bsp) / [`xiaomi-xring-o1-kernel`](https://github.com/PaeoniaOS-Devices/xiaomi-xring-o1-kernel) |

### 2. 桌面点亮与硬件加速推进（`Stage 1-2`）

| 机型（代号） | 芯片平台 | 形态 | 工程进展与验证状态 | 硅片团队与仓库 |
| :--- | :--- | :---: | :--- | :--- |
| **华为擎云 L420x**（`huawei/qingyun-l420x`） | 海思麒麟 `Kirin 9000C`（`charlotte`） | `laptop` | **Stage 1**：基于未改原厂桌面内核实现最小启动与 CPU/DRM 实时帧输出（`drm-query`、开机画面、软件桌面），以以太网 SSH/SCP 为主；原生 OHOS 桌面受阻于 `SA10`，GPU/HVGR 尚未启动 | `team-hisilicon-charlotte`（`@echx9`）<br>[`hisilicon-charlotte-bsp`](https://github.com/PaeoniaOS-Devices/hisilicon-charlotte-bsp) / [`hisilicon-charlotte-kernel`](https://github.com/PaeoniaOS-Devices/hisilicon-charlotte-kernel)（公开） |
| **Apple iPhone 6s / 6s Plus**（`apple/snowcastle`） | Apple `A9`（`S8000 / S8003`） | `phone` | **Stage 1-2**：16K 页主线 Linux 内核已在真机点亮 OpenHarmony 桌面并推进实验性 Mesa PowerVR（`pvr` + Zink）Vulkan 硬件加速，正在 `2+2` 工作区整备迁移 | `team-apple-a9`（`@NanoTurtle1145`）<br>`apple-a9-{bsp,kernel}`（私有孵化） |

### 3. 芯片组私有孵化就绪（`2+2` Workspace Ready）

| 机型（代号） | 芯片平台 | 形态 | 工程进展与验证状态 | 硅片团队与维护者 |
| :--- | :--- | :---: | :--- | :--- |
| **小米平板 7 Ultra**（`xiaomi/jinghu`） | 小米玄戒 `XRING O1` | `tablet` | Stage 0-1 点亮推进中，共享公开 `xiaomi-xring-o1-{bsp,kernel}` | `team-xiaomi-xring-o1`（`@wfqefwqf`、`@ayyy7128`、`@Lw5959`） |
| **小米平板 7S Pro 12.5**（`xiaomi/violin`） | 小米玄戒 `XRING O1` | `tablet` | `2+2` 工作区就绪，共享公开 `xiaomi-xring-o1-{bsp,kernel}` | `team-xiaomi-xring-o1`（`@ChaYeWuu`） |
| **华为 MatePad Air 2024 柔光版**（`huawei/bky-w20n`） | 海思麒麟 `Kirin T90`（`charlotte`） | `tablet` | `2+2` 工作区就绪，共享公开 `hisilicon-charlotte-{bsp,kernel}` | `team-hisilicon-charlotte`（`@ljlVink`、`@Hi-Jiajun`） |
| **一加平板 3 Pro**（`oneplus/opd2513`） | 高通骁龙 `SM8850`（第五代骁龙 8 至尊版） | `tablet` | `2+2` 工作区就绪，共享 `qualcomm-common` | `team-qualcomm-sm8850`（`@ljlVink`） |
| **荣耀 WIN**（`honor/aap-an00`） | 高通骁龙 `SM8850`（第五代骁龙 8 至尊版） | `phone` | `2+2` 工作区就绪，共享 `qualcomm-common` | `team-qualcomm-sm8850`（`@Moss37`） |
| **小米平板 6S Pro 12.4**（`xiaomi/sheng`） | 高通骁龙 `SM8550`（骁龙 8 Gen 2） | `tablet` | `2+2` 工作区就绪，共享 `qualcomm-common` | `team-qualcomm-sm8550`（`@Mark8924`） |
| **华为 MatePad 11**（`huawei/dby-w09`） | 高通骁龙 `SM8250`（骁龙 865） | `tablet` | `2+2` 工作区就绪，共享 `qualcomm-common` | `team-qualcomm-sm8250`（`@UBC2008`） |
| **小米平板 5 Pro**（`xiaomi/elish`） | 高通骁龙 `SM8250-AC`（骁龙 870） | `tablet` | `2+2` 工作区就绪，共享 `qualcomm-common` | `team-qualcomm-sm8250`（`@Lw5959`） |
| **OPPO R11s**（`oppo/r11s`） | 高通骁龙 `SDM660`（骁龙 660） | `phone` | 主线 Linux + `edk2-msm` UEFI 底座就绪，OHOS 适配与 Mesa Freedreno `FD5xx` 协同轨推进中 | `team-qualcomm-sdm660`（`@NanoTurtle1145`） |
| **摩托罗拉 Moto G54 5G**（`motorola/cancunf`） | 联发科天玑 `MT6855`（天玑 7020） | `phone` | `2+2` 工作区就绪，处于私有孵化阶段 | `team-mediatek-mt6855`（`@Cookie222333`） |

> **私有孵化仓说明**：`PaeoniaOS-Devices` 下的私有孵化仓对组织内全部 `@PaeoniaOS-Devices/team-all-porters` 成员开放只读（`triage`）透明互看，达到 Stage 3 后经零二进制干净历史脱敏导出方可公开；所有 `*-firmware` 仓库永久保持私有。

---

## 快速上手

克隆本旗舰总仓即可使用内置零外部依赖引导器（仅需 Python 3.11+ 标准库）：

```bash
git clone https://github.com/PaeoniaOS/PaeoniaOS.git
cd PaeoniaOS

# 查看跨芯片核心组件与全部 9 大芯片系 / 13 台在研机型
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun

# 预览目标机型的跨芯片底座 + 2+2 仓库检出计划（默认 --dry-run 安全模式）
./paeonia init --device xiaomi/dijun --dry-run

# 可选：预览 OHOS 软链目录布局或执行实际克隆
./paeonia init --device xiaomi/dijun --layout ohos-symlink --dry-run
./paeonia init --device xiaomi/dijun --workspace ./workspace --execute
```

如果你习惯使用 Google `git-repo`，也可通过标准清单一键同步全部公开底座、公共驱动池与公开芯片 BSP/Kernel 仓库：

```bash
repo init -u https://github.com/PaeoniaOS/PaeoniaOS.git -b main -m manifests/default.xml
repo sync -j$(nproc)
```

---

## 核心仓库矩阵

### `PaeoniaOS` 核心组件与公共驱动复用池（9 座核心/公共仓 + 组织治理仓）

| 仓库 | 分层 | 开源协议 | 核心职责 |
| :--- | :--- | :--- | :--- |
| [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) | 核心运行态 | `Apache-2.0` | 跨芯片 `early-bringup` PID1、`sidecar-runtime`、`hybris-bridge` GPU 桥接、`device-parts` 与容器运行态 |
| [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) | 构建工具链 | `Apache-2.0` | 声明式 `device.yaml` Schema、路线 A/B BYOF 规划器、统一 16 并发 EROFS 工具链与 `hotbind` 热调夹具 |
| [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) | 内核校验 | `MIT` | 纯 Python 离线校验工具箱，覆盖 Linux GKI 6.x ABI、KMI、KCFI、BTF 与设备树叠加层 |
| [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery) | 图形恢复 | `Apache-2.0` | 跨芯片图形恢复核心引擎（`LVGL` 界面、`Fastbootd`、`HDC Sideload` 与启动控制核心） |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | 内核复用池 | `GPL-2.0-only` | 跨芯片 OHOS 通用内核驱动与 Kconfig 片段（`accesstokenid`、`ashmem`、`ion-compat` 与多版本 LTS 配置） |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | 图形复用池 | `MIT` | 跨芯片 Mesa 3D OpenHarmony WSI、Vulkan ICD 模板与 `Turnip`/`Freedreno`/`PowerVR`/`PanVK`/`Venus` 配方 |
| [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) | 机型总索引 | `Apache-2.0` | 权威板级档案注册表（`devices/<厂商>/<代号>/`）与全员在研花名册 `PORTING-MATRIX.zh-CN.md` |
| [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin) | 可选插件集 | 多协议独立授权 | 严格按子目录物理隔离许可的可选独立扩展插件 |
| [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs) | 官方文档站 | `CC-BY-4.0` | 中英双语 VitePress 文档站源码，线上地址 [`paeoniaos.com/zh/`](https://paeoniaos.com/zh/) |
| [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github) | 社区治理 | `MIT` | 组织首页、合规准则、品牌资产、Issue 模板与跨仓可复用 CI 门禁 |

### `PaeoniaOS-Devices` 标准 `2+2` 芯片与机型架构

[`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) 将芯片级共用逻辑与具体单机板级配置彻底解耦，确保同芯片多机型绝不重复造轮子：

- **芯片公共双仓（`2`）**：`<厂商>-<芯片>-bsp`（`Apache-2.0`）+ `<厂商>-<芯片>-kernel`（`GPL-2.0-only`），另配跨代高通用户态复用池 [`qualcomm-common`](https://github.com/PaeoniaOS-Devices/qualcomm-common)（`qrtr-glink`、`audio-spf`、`fastrpc`、`wcn-connectivity`）。
- **单机配对双仓（`+2`）**：`<品牌>-<代号>-overlay`（`Apache-2.0`，单机板级覆盖层）+ `<品牌>-<代号>-firmware`（**永久私有**固件清单与本地 BYOF 隔离仓，由 CI 防误公开保险丝硬锁保护）。

<p align="center">
  <img src="assets/ecosystem-map.svg" width="900" alt="PaeoniaOS 多仓生态拓扑图" />
</p>

---

## 工程文档与声明式清单

- **整体架构与双路线说明**：[`Documentation/ARCHITECTURE.zh-CN.md`](Documentation/ARCHITECTURE.zh-CN.md)（[English](Documentation/ARCHITECTURE.md)）
- **新芯片/新机型一页纸通关清单**：[`Documentation/PORTING-CHECKLIST.zh-CN.md`](Documentation/PORTING-CHECKLIST.zh-CN.md)（[English](Documentation/PORTING-CHECKLIST.md)）
- **机器可读声明式总清单**：[`manifests/components.toml`](manifests/components.toml)、[`manifests/devices.toml`](manifests/devices.toml)、[`manifests/default.xml`](manifests/default.xml)
- **官方文档站点**：[`https://paeoniaos.com/zh/`](https://paeoniaos.com/zh/)

---

## 社区交流、贡献与开源协议

- **GitHub Discussions 讨论区**：[`PaeoniaOS/PaeoniaOS/discussions`](https://github.com/PaeoniaOS/PaeoniaOS/discussions)
- **QQ 交流群**：`913205784`
- **申请新机型接入 / 认领跨芯片公共模块**：前往 [`PaeoniaOS/.github`](https://github.com/PaeoniaOS/.github/issues/new/choose) 提交对应模板 Issue
- **参与贡献与安全披露**：请参阅 [`CONTRIBUTING.zh-CN.md`](CONTRIBUTING.zh-CN.md)（所有提交强制 DCO 1.1 `git commit -s`）与 [`SECURITY.zh-CN.md`](SECURITY.zh-CN.md)
- **开源协议**：本仓依据 [Apache License 2.0](LICENSE) 开源（详见 [`NOTICE`](NOTICE)）。PaeoniaOS 为独立开源社区项目，与华为、开放原子开源基金会、小米、高通、联发科、Apple 或任何硬件厂商无官方隶属关系。
