[English](ARCHITECTURE.md) | **简体中文**

# PaeoniaOS 整体架构与多芯片解耦模型

PaeoniaOS 是将 **HarmonyOS 与 OpenHarmony** 移植到非原生 ARM64 与 x86_64 硬件的开源适配工程生态，**并非独立操作系统或新发行版**。本文档定义社区的双路线模型、5 大跨芯片核心运行态模块、公共内核与 Mesa 图形复用池，以及 `2+2` 芯片/机型仓库边界。

---

## 1. 「一底两顶」双路线模型

共享南向基础设施（`southbound-oss`）同时支撑两条严格合规的上层路线，并确保全部公开仓库的闭源二进制托管量恒为 **0 字节**：

| 维度 | 路线 A：纯开源 `ohos-oss` 基座 | 路线 B：本地 BYOF 合成（`hmos-donor`） |
| :--- | :--- | :--- |
| **系统来源** | 上游开源 `OpenHarmony`（`Apache-2.0`） | 设备持有人在本人电脑读取自有已解锁设备的只读分区（**Bring Your Own Firmware**），经 `PaeoniaOS/builder` 本地合成 |
| **图形渲染栈** | 开源 `Mesa 3D`（`Turnip`、`Freedreno`、`PowerVR`、`PanVK`、`Venus`）或 DRM/KMS 软件回退 | 开源 GPU 驱动或通过进程内 `hybris-bridge` 桥接本地原厂用户态驱动 |
| **分发合规边界** | 100% 公开源码构建，零闭源组件 | 社区零闭源固件托管，仅分发开源工具链与声明式 `device.yaml` 规格 |
| **核心工程目标** | Day-1 早期点亮、主线/GKI 内核验证、开源 Mesa 图形研发与长期纯开源路线 | 轻侵入释放真机硬件能力（优先 `bind-mount` 而不重压 `system.img`） |

### 重仓切向纯开源 `ohos-oss` 的 `>= 2/3` 客观切换判据

当以下 3 项客观判据至少满足 2 项（`>= 2/3`）时，社区主力研发全面切向路线 A（`ohos-oss`）：

1. 开源兼容层能够稳定覆盖主流日常核心应用。
2. 开源 `window_scene_board` 与系统基础应用套件达到社区可持续维护水准。
3. 本地 BYOF 合成路线因上游限制不再可持续，或纯开源技术栈在体验上全面追平消费级水准。

---

## 2. 五大跨芯片核心运行态模块（`PaeoniaOS/core`）

为彻底消除不同芯片团队之间的代码复制，跨芯片通用运行态代码集中沉淀于 [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core)（`Apache-2.0`）：

1. **`early-bringup`**：早期 `stage1-init`、`misc` 环形首秒日志、串口与 ConfigFS `USB ACM` 调试通道、`usb-udc-guard` 以及防砖回滚保护。
2. **`sidecar-runtime`**：独立 C11 伴生守护进程，承载属性区代理、挂载编排、音频/传感器/蓝牙桥接与严格 seccomp/cgroup 隔离。
3. **`hybris-bridge`**：进程内 Bionic 加载器与 GPU 路由跳板（`TPIDR_EL0` 安全 TLS 切换、WSI 桥接、延迟符号解析），与南向开源接口保持物理分层。
4. **`device-parts`**：与芯片无关的系统基础组件，包括原生开机动画播放器以及基于 `capabilities.json` 驱动的硬件控制中心（`control-center`）。
5. **`android-container`**：低开销容器运行态边界（`XComponent` 或 DRM/Wayland 视口移交、`FUSE_PASSTHROUGH`、`cgroup.freeze`），为阶段二纯开源容器后端预留零侵入插槽。

---

## 3. 三大跨芯片公共复用池

```mermaid
flowchart TD
    Hub["PaeoniaOS/PaeoniaOS (声明式清单与 ./paeonia 引导器)"]
    Core["PaeoniaOS/core (五大核心运行态模块)"]
    Tools["PaeoniaOS/builder + gki-sdk + recovery"]
    KPool["PaeoniaOS/ohos-kernel-drivers (GPL-2.0-only)"]
    GPool["PaeoniaOS/mesa-ohos (MIT)"]
    QPool["PaeoniaOS-Devices/qualcomm-common (Apache-2.0)"]
    SoC["PaeoniaOS-Devices/<厂商>-<芯片>-{bsp,kernel}"]
    Board["PaeoniaOS-Devices/<品牌>-<代号>-{overlay,firmware}"]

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

| 公共复用池 | 协议与可见性 | 覆盖范围 |
| :--- | :--- | :--- |
| [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers) | `GPL-2.0-only`（公开） | 跨芯片 OHOS 通用内核驱动（`accesstokenid/`、`ashmem/`、`ion-compat/`）与多 LTS/主线版本 Kconfig 片段（`5.10`、`6.6`、`6.12`、`6.18`） |
| [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos) | `MIT`（公开） | OpenHarmony WSI（`wsi-ohos/`）、Vulkan ICD 模板（`icd/`）以及开源 GPU 驱动配方（`Turnip`、`Freedreno FD5xx`、`PowerVR pvr + Zink`、`PanVK`、`Venus`） |
| [`PaeoniaOS-Devices/qualcomm-common`](https://github.com/PaeoniaOS-Devices/qualcomm-common) | `Apache-2.0`（私有孵化） | 跨代高通通用用户态共享适配（`qrtr-glink/`、`audio-spf/`、`fastrpc/`、`wcn-connectivity/`），由 `SM8850`、`SM8550`、`SM8250`、`SDM660` 团队共建共享 |

---

## 4. `2+2` 芯片/机型解耦与公私保险丝

[`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices) 中每台确认在研设备均配备四座职责与许可严格隔离的仓库：

| 仓库命名规范 | 开源协议 | 可见性生命周期 | 职责边界 |
| :--- | :--- | :--- | :--- |
| `<厂商>-<芯片>-bsp` | `Apache-2.0` | 私有孵化 -> Stage 3+ 脱敏公开 | 芯片级共享 HAL、VDI/HDI 桥接、恢复绑定与 `profiles/<厂商>/<代号>/` |
| `<厂商>-<芯片>-kernel` | `GPL-2.0-only` | 私有孵化 -> Stage 3+ 脱敏公开 | 纯文本内核补丁栈、`.dts`/`.dtsi` 设备树、defconfig 与树外内核模块 C 源码 |
| `<品牌>-<代号>-overlay` | `Apache-2.0` | 私有孵化 -> Stage 3+ 脱敏公开 | 单机板级覆盖配置、屏参/触控/音频微调与板级 `BUILD.gn` / `common/` 挂接 |
| `<品牌>-<代号>-firmware` | 无开源再分发许可 | **永久私有**（严禁翻公） | 本地 BYOF 固件校验清单（`SHA256SUMS.example`）、校准分区映射与私有暂存 |

### 自动化可见性与合规保险丝

1. **永久私有后缀硬锁**：`PaeoniaOS/.github/.github/workflows/reusable-hygiene-gate.yml@main` 会在第一步立即校验，凡是 **Public** 仓库命中 `-firmware`、`-dev`、`-private` 后缀或仍开启 `incubation_mode: true`，直接以 `exit 1` 阻断。
2. **全员私仓透明只读互看**：`PaeoniaOS-Devices` 内全部活跃私仓统一向 `@PaeoniaOS-Devices/team-all-porters` 授予只读 `triage` 权限，写权（`maintain`）按芯片组团队严格隔离。
3. **零二进制干净历史毕业导出**：任何在私有孵化阶段曾存放过草稿二进制文件的仓库均严禁直接切换公开，必须经零二进制干净历史导出并通过严格公开 CI 门禁后方可上线。
