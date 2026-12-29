[English](PORTING-CHECKLIST.md) | **简体中文**

# 芯片与机型移植清单

从 Day-0 硬件防砖到 `2+2` 建仓和 Stage 3+ 毕业公开的检查步骤。各阶段正式定义见 [`DEVICE-GUIDELINES.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/DEVICE-GUIDELINES.zh-CN.md)。

## 阶段 0：硬件安全准备

- [ ] 在用户态拉起前以 `ro,norecovery` 挂载 `persist`、`modem`、`nv` 及出厂校准分区。
- [ ] 实测原厂 `boot`/`init_boot`/`vendor_boot` 或 UEFI 链式引导能从 Fastboot / 恢复模式无损回滚。
- [ ] 无人值守息屏测试时切断面板供电（`BRI=0`）防 OLED 烧屏，长时压测开启温控限流或旁路供电。

## 阶段 1：早期点亮（`Stage 0`）

- [ ] 至少打通一条早期日志通道：UART 串口、`misc` 环形首秒日志、以太网控制台，或 [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core) `early-bringup` 的 ConfigFS `USB ACM`。
- [ ] 记录引导链信息：引导方式（`Android bootimg`、`edk2` UEFI 或 `GRUB`/`EFI`）、内核页大小（`4 KiB` 或 `16 KiB`）与基线内核版本。
- [ ] 确认 `stage1-init` 挂载基础文件系统时不会动到宿主机用户分区。

## 阶段 2：内核校验与 OHOS IPC（`Stage 1`）

- [ ] GKI 机型刷机前用 [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk) 离线校验内核 Image、`.ko` 模块、`KMI`、`KCFI`、`BTF` 与 `DTBO`。
- [ ] 直接集成 [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers)（`accesstokenid`、`ashmem`、`ion-compat` 与 LTS Kconfig 片段），不在各芯片仓重写。
- [ ] 验证 `switch_root` 能拉起 OpenHarmony `init`，并提供可用的 `hdc` 或以太网 SSH。

## 阶段 3：显示、输入与 Mesa 图形（`Stage 2`）

- [ ] 验证 DRM/KMS 原子提交，确认 CRTC/Connector 枚举正常并有实时画面（`drm-query`、开机画面或软件桌面）。
- [ ] 调通触控或键鼠/触控板事件，以及 USB/Wi-Fi/以太网连接。
- [ ] 接入 [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos)（`wsi-ohos/` 与 Vulkan ICD 模板）推进 `Turnip`、`Freedreno`、`PowerVR`（`pvr` + Zink）、`PanVK` 或 `Venus`。

## 阶段 4：`2+2` 接入与毕业公开（`Stage 3-4`）

- [ ] 写跨芯片复用模块前，先提 [公共模块认领 RFC](https://github.com/PaeoniaOS/.github/issues/new?template=shared_module_rfc.yml) 防撞车。
- [ ] 在 `PaeoniaOS/.github` 提交 [New Device Intake](https://github.com/PaeoniaOS/.github/issues/new?template=new_device_intake.yml) Issue，附上点亮日志与维护者账号以开通 `2+2` 仓库。
- [ ] 预览并拉起本地工作区：
  ```bash
  ./paeonia show <厂商>/<代号>
  ./paeonia init --device <厂商>/<代号> --layout standard --dry-run
  ```
- [ ] 在 [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices) 添加 `devices/<厂商>/<代号>/device.yaml` 与 `capabilities.json`，并用 [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder) 跑 Schema 校验。
- [ ] 公开前过齐门禁：
  - 公开树零专有二进制（原厂固件只放在永久私有 `*-firmware` 仓）。
  - 零私钥、设备 PII、个人开发机 `/home/<username>/` 路径或内部闭源小版本号。
  - 全部提交带 DCO 1.1 签名（`git commit -s`）。
  - 导出零二进制干净历史，并在 `incubation_mode: false` 下跑通 `reusable-hygiene-gate.yml@main`。
  - Stage 4 日用目标还需验证 `SELinux Enforcing=1`（`neverallow == 0`）、深度休眠与多次冷启动。
