[English](ARCHITECTURE.md) | **简体中文**

# PaeoniaOS 架构说明

PaeoniaOS 为非原生 ARM64 与 x86_64 设备提供运行 **HarmonyOS 与 OpenHarmony** 所需的开源硬件适配、内核与恢复工具链。它不是独立操作系统或发行版。

## 双路线模型（「一底两顶」）

同一套开源南向适配层（`southbound-oss`）支撑两条构建路线，所有公开仓库的闭源二进制托管量恒为 0 字节：

| 对比项 | 路线 A（纯开源 `ohos-oss`） | 路线 B（本地 BYOF `hmos-donor`） |
| :--- | :--- | :--- |
| 系统来源 | 上游 `OpenHarmony`（`Apache-2.0`） | 本机提取已解锁设备只读分区，由 `builder` 规划合成 |
| 图形栈 | `Mesa 3D` 或 DRM/KMS 软件路径 | 开源 GPU 驱动或进程内 `hybris-bridge` 桥接本地库 |
| 分发边界 | 直接从公开源码树构建 | 远端零闭源，仅发布开源工具链与 `device.yaml` |
| 适用场景 | Day-1 点亮、内核验证与开源 Mesa 研发 | 轻侵入释放硬件（优先 `bind-mount`） |

以下 3 项条件同时满足至少 2 项时，社区主力研发转向路线 A（`ohos-oss`）：
1. 开源兼容层能够稳定运行主流日常应用。
2. 开源 `window_scene_board` 与系统基础应用达到社区可持续维护水平。
3. 本地 BYOF 受上游变化不再可行，或纯开源方案的日用体验追平当前路线。

## 核心运行时（`PaeoniaOS/core`）

跨芯片通用运行时代码集中放在 [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core)（`Apache-2.0`），各芯片仓不重复拷贝：

- `early-bringup`：早期 `stage1-init`、`misc` 环形首秒日志、串口与 ConfigFS `USB ACM` 调试通道、USB 复合通道监控（`usb-udc-guard`）及回滚钩子。
- `sidecar-runtime`：独立 C11 守护进程，负责属性区代理、挂载编排（含关键分区 `ro,norecovery` 只读挂载保护）以及音频/传感器/蓝牙辅助逻辑，运行在 seccomp 与 cgroup 隔离下。
- `hybris-bridge`：进程内 Bionic 加载器与 GPU 跨 ABI 桥接层（`TPIDR_EL0` 双 TLS 切换、WSI 桥接、延迟符号解析），与南向接口分层隔离。
- `device-parts`：与芯片无关的用户态组件，包含 120 Hz 原生开机动画播放器以及读取 `capabilities.json` 的 `control-center`。
- `android-container`：Android 容器运行时视口边界（`XComponent` 或 DRM/Wayland 移交、`FUSE_PASSTHROUGH`、`cgroup.freeze`），后续替换纯开源容器后端时无需改动 `southbound-oss`。

## 跨芯片公共复用池

```mermaid
flowchart TD
    Hub["PaeoniaOS/PaeoniaOS (清单与 ./paeonia CLI)"]
    Core["PaeoniaOS/core (5 个运行时模块)"]
    Tools["PaeoniaOS/builder + gki-sdk + recovery"]
    KPool["PaeoniaOS/ohos-kernel-drivers (RFC 骨架)"]
    GPool["PaeoniaOS/mesa-ohos (RFC 骨架)"]
    QPool["PaeoniaOS-Devices/qualcomm-common (私有孵化)"]
    SoC["PaeoniaOS-Devices/厂商-芯片-bsp 与 kernel"]
    Board["PaeoniaOS-Devices/品牌-代号-overlay 与 firmware"]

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

| 复用池 | 协议与状态 | 规划内容 |
| :--- | :--- | :--- |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only`（公开，RFC 骨架） | 规划 `accesstokenid/`、`ashmem/`、`ion-compat/` 与 LTS Kconfig（源码待合入） |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT`（公开，RFC 骨架） | 规划 `wsi-ohos/`、`icd/` 与开源 GPU 驱动配方（源码待合入） |
| `PaeoniaOS-Devices/qualcomm-common` | `Apache-2.0`（私有孵化） | 跨代高通用户态共用层（`qrtr-glink`、`audio-spf`、`fastrpc`、`wcn-connectivity`） |

## `2+2` 仓库分层与可见性保险丝

[`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) 中每台在研机型对应四座仓库，芯片共用代码与单机覆盖层按协议和可见性拆开：

| 仓库模式 | 协议 | 可见性 | 职责范围 |
| :--- | :--- | :--- | :--- |
| `vendor-soc-bsp` | `Apache-2.0` | 私有孵化 -> Stage 3+ 公开 | 芯片级 HAL、VDI/HDI 桥接与 `profiles/` |
| `vendor-soc-kernel` | `GPL-2.0-only` | 私有孵化 -> Stage 3+ 公开 | 纯文本内核补丁、设备树、defconfig 与树外 `.c` 模块 |
| `brand-codename-overlay` | `Apache-2.0` | 私有孵化 -> Stage 3+ 公开 | 单机板级覆盖配置与 `BUILD.gn` / `common/` 挂接 |
| `brand-codename-firmware` | 无再分发许可 | 永久私有 | 本地 BYOF 校验清单（`SHA256SUMS.example`）与私有暂存 |

CI 强制执行的可见性与历史约束：
- `PaeoniaOS/.github/.github/workflows/reusable-hygiene-gate.yml@main` 在第一步校验：任何公开仓库只要以 `-firmware`、`-dev`、`-private` 结尾或带有 `incubation_mode: true`，直接以 `exit 1` 阻断。
- `PaeoniaOS-Devices` 内全部活跃私仓统一向 `@PaeoniaOS-Devices/team-all-porters` 开放只读 `triage`，写权（`maintain`）按芯片组隔离。
- 私有孵化期存过草稿二进制的仓库不会直接切换公开，毕业时单独导出零二进制干净历史并通过公开 CI 后再上线。
