[English](PORTING-CHECKLIST.md) | **简体中文**

# 新芯片与新机型一页纸通关清单

本清单浓缩了从 Day-0 硬件防砖准备到接入 `2+2` 仓库体系并毕业公开的全流程关键节点。完整阶段定义请参阅 [`DEVICE-GUIDELINES.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/DEVICE-GUIDELINES.zh-CN.md)。

---

## 阶段 0：硬件防砖前置守则（必检，切勿跳过）

- [ ] **校准与基带分区只读保护**：确认 `persist`、`modem`、`nv` 及出厂校准分区在用户态启动前以 `ro,norecovery` 挂载，杜绝意外写坏。
- [ ] **验证无损回滚镜像**：确认原厂 `boot`/`init_boot`/`vendor_boot` 或 UEFI 链式引导可随时通过 Fastboot / 恢复模式无损回滚。
- [ ] **OLED 防烧屏与电池保护**：无人值守息屏测试确保面板断电（`BRI=0`），长时压测开启温控限流或旁路供电保护。

---

## 阶段 1：Day-1 早期点亮（`Stage 0`）

- [ ] **打通首秒日志通道**：优先接入至少一条早期日志链路（串口 UART、`misc` 环形首秒日志、以太网控制台或 [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) `early-bringup` 的 ConfigFS `USB ACM`）。
- [ ] **记录引导链与基线**：写明引导方式（`Android bootimg`、`edk2` UEFI 或桌面 `GRUB`/`EFI`）、内核页大小（`4 KiB` 或 `16 KiB`）与内核版本基线。
- [ ] **验证干净 PID1 移交**：确认早期 `stage1-init` 安全挂载基础文件系统且不破坏宿主机用户分区。

---

## 阶段 2：内核防砖体检与 OHOS IPC（`Stage 1`）

- [ ] **运行离线 GKI/ABI 体检（面向 GKI 目标机）**：刷机前使用 [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) 离线校验内核镜像、`.ko` 模块、`KMI`、`KCFI`、`BTF` 与 `DTBO`，提前拦截 ABI/符号不匹配导致的无限重启。
- [ ] **复用跨芯片 OHOS 内核驱动**：直接集成 [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers)（`accesstokenid`、`ashmem`、`ion-compat` 与多版本 Kconfig 片段），避免在各芯片仓重复重写。
- [ ] **打通稳定 Shell / `hdc`**：验证 `switch_root` 正常拉起 OpenHarmony `init` 并提供稳定 `hdc` 或以太网 SSH 调试通道。

---

## 阶段 3：显示、输入与 Mesa 图形点亮（`Stage 2`）

- [ ] **验证 DRM/KMS 原子提交**：确认 CRTC/Connector 枚举正常并输出实时帧（`drm-query`、开机画面或 CPU 软件桌面）。
- [ ] **调通输入与网络**：验证触控或键鼠/触控板事件上报以及稳定的 USB/Wi-Fi/以太网连接。
- [ ] **接入 `PaeoniaOS/mesa-ohos` 图形复用池**：复用 [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos)（`wsi-ohos/` 与 Vulkan ICD 模板）推进 `Turnip`、`Freedreno`、`PowerVR`（`pvr` + Zink）、`PanVK` 或 `Venus` 硬件加速。

---

## 阶段 4：`2+2` 接入、公共复用与公开毕业（`Stage 3-4`）

- [ ] **跨芯片公共能力先认领再动工**：开发跨芯片复用模块前先提交 [跨芯片公共模块认领防撞卡](https://github.com/PaeoniaOS/.github/issues/new?template=shared_module_rfc.yml)，避免多人撞车。
- [ ] **申请建置 `2+2` 仓库体系**：在 `PaeoniaOS/.github` 提交 [New Device Intake](https://github.com/PaeoniaOS/.github/issues/new?template=new_device_intake.yml) Issue，附上实机点亮日志与维护者账号。
- [ ] **一键拉齐本地工作区**：
  ```bash
  ./paeonia show <厂商>/<代号>
  ./paeonia init --device <厂商>/<代号> --layout standard --dry-run
  ```
- [ ] **登记声明式机型档案**：在 [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) 提交 `devices/<厂商>/<代号>/device.yaml` 与 `capabilities.json`，并用 [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) 完成 Schema 校验。
- [ ] **严格通过公开毕业门禁**：
  - 零专有二进制（原厂固件仅留存在永久私有 `*-firmware` 仓内）。
  - 零私钥、设备隐私、个人开发机 `/home/<username>/` 路径或内部闭源小版本号。
  - 全部提交携带 DCO 1.1 签署（`git commit -s`）。
  - 毕业公开须采用零二进制干净历史导出，并在 `incubation_mode: false` 严格模式下跑通 `reusable-hygiene-gate.yml@main`。
  - 面向 Stage 4 日用就绪：验证 `SELinux Enforcing=1`（`neverallow == 0`）、深度休眠功耗与多次冷启动稳定性。
