[English](CONTRIBUTING.md) | **简体中文**

# PaeoniaOS/PaeoniaOS 贡献指南

`PaeoniaOS/PaeoniaOS` 是社区的公开旗舰总仓、声明式清单索引与跨芯片工作区引导入口。向 `PaeoniaOS` 与 `PaeoniaOS-Devices` 提交代码或文档须统一遵循以下 DCO 署名与合规规则。

---

## 1. DCO 1.1 原创声明签名（强制 `Signed-off-by`）

每次提交都必须通过 `git commit -s` 附带符合 [DCO 1.1](https://developercertificate.org/) 的签署行：

```bash
git config user.name "YourGitHubHandle"
git config user.email "<ID>+YourGitHubHandle@users.noreply.github.com"
git commit -s -m "docs(manifest): register new silicon entry"
```

提交说明末尾须包含：

```text
Signed-off-by: YourGitHubHandle <<ID>+YourGitHubHandle@users.noreply.github.com>
```

---

## 2. 发起 PR 前本地自测

修改 `manifests/`、`scripts/` 或 `Documentation/` 后，请在本地运行完整单元测试与命令行冒烟验证：

```bash
python3 -B -m unittest discover -s tests -v
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
```

---

## 3. 合规检查与双组织归仓路由

1. **零专有二进制与字体文件**：严禁提交 `.so`、`.ko`、`.img`、`.erofs`、`.hap`、`.apk`、`.ta`、`.bin`、`.fw`、`.dtb`、`.dtbo`、`.aml`、`.o`、`.a`、`.pyc`、`.ttf`、`.otf`、`.sdf` 或位图文件（本仓 `assets/` 仅放纯矢量 SVG）。
2. **零私钥、设备隐私与开发机路径**：清理序列号、IMEI、真实 MAC 地址、私钥以及个人 `/home/<username>/` 绝对路径。
3. **零闭源内部小版本号**：公开文档聚焦开源工程阶段、主线/GKI 内核版本与可复现开源工具链。
4. **按仓分工（避免跨仓复制代码）**：
   - 跨芯片核心运行态 -> [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core)（`Apache-2.0`）
   - 构建 CLI、Schema、BYOF 规划器与 `fs-tools` -> [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder)（`Apache-2.0`）
   - 纯 Python GKI 6.x 内核校验工具箱 -> [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk)（`MIT`）
   - 跨芯片图形恢复核心引擎 -> [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery)（`Apache-2.0`）
   - 跨芯片 OHOS 通用内核驱动复用池 -> [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers)（`GPL-2.0-only`）
   - 跨芯片 Mesa 3D OpenHarmony 图形复用池 -> [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos)（`MIT`）
   - 机型登记注册表与在研花名册 -> [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices)（`Apache-2.0`）
   - 可选多协议独立扩展插件 -> [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin)
   - 中英双语官方文档站 -> [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs)（`CC-BY-4.0`）
   - 特定芯片 BSP/内核与机型 `2+2` 四件套仓库 -> [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices)

完整组织治理与法律合规政策请参阅 [`PaeoniaOS/.github/CONTRIBUTING.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.zh-CN.md) 与 [`PaeoniaOS/.github/LEGAL.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.zh-CN.md)。
