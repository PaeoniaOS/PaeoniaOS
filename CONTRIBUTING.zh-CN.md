[English](CONTRIBUTING.md) | **简体中文**

# PaeoniaOS/PaeoniaOS 贡献指南

向 `PaeoniaOS` 与 `PaeoniaOS-Devices` 提交代码或文档均须签署 DCO 1.1 并通过公开仓库门禁。

## DCO 1.1 签名

每次提交使用 `git commit -s` 签署 [DCO 1.1](https://developercertificate.org/)：

```bash
git config user.name "YourGitHubHandle"
git config user.email "<ID>+YourGitHubHandle@users.noreply.github.com"
git commit -s -m "docs(manifest): register new silicon entry"
```

提交信息末尾需包含：

```text
Signed-off-by: YourGitHubHandle <<ID>+YourGitHubHandle@users.noreply.github.com>
```

## 本地校验

修改 `manifests/`、`scripts/` 或 `Documentation/` 后，提 PR 前先在本地跑通：

```bash
python3 -B -m unittest discover -s tests -v
./paeonia list-components
./paeonia list-devices
./paeonia show xiaomi/dijun
./paeonia init --device xiaomi/dijun --dry-run
```

## 合规检查与归仓路由

- 不提交 `.so`、`.ko`、`.img`、`.erofs`、`.hap`、`.apk`、`.ta`、`.bin`、`.fw`、`.dtb`、`.dtbo`、`.aml`、`.o`、`.a`、`.pyc`、`.ttf`、`.otf`、`.sdf` 或位图文件（`assets/` 仅放矢量 SVG）。
- 清理序列号、IMEI、真实 MAC、私钥、个人 `/home/<username>/` 路径与闭源内部小版本号。
- 按所属仓库提交：
  - 跨芯片运行时 -> [`PaeoniaOS/core`](https://github.com/PaeoniaOS/core)（`Apache-2.0`）
  - 构建 CLI、Schema、BYOF 规划器与 `fs-tools` -> [`PaeoniaOS/builder`](https://github.com/PaeoniaOS/builder)（`Apache-2.0`）
  - GKI 6.x ABI/KMI/KCFI/BTF/DTBO 工具 -> [`PaeoniaOS/gki-sdk`](https://github.com/PaeoniaOS/gki-sdk)（`MIT`）
  - 图形恢复环境（PaeoniaOS Recovery） -> [`PaeoniaOS/recovery`](https://github.com/PaeoniaOS/recovery)（`Apache-2.0`）
  - 跨芯片 OHOS 内核驱动与 Kconfig -> [`PaeoniaOS/ohos-kernel-drivers`](https://github.com/PaeoniaOS/ohos-kernel-drivers)（`GPL-2.0-only`）
  - Mesa 3D OpenHarmony WSI 与 GPU 配方 -> [`PaeoniaOS/mesa-ohos`](https://github.com/PaeoniaOS/mesa-ohos)（`MIT`）
  - 机型登记与矩阵 -> [`PaeoniaOS/devices`](https://github.com/PaeoniaOS/devices)（`Apache-2.0`）
  - 独立多协议插件 -> [`PaeoniaOS/plugin`](https://github.com/PaeoniaOS/plugin)
  - 双语文档站 -> [`PaeoniaOS/docs`](https://github.com/PaeoniaOS/docs)（`CC-BY-4.0`）
  - 特定芯片 BSP/内核与机型 `2+2` 仓库 -> [`PaeoniaOS-Devices`](https://github.com/PaeoniaOS-Devices)

完整组织规范见 [`PaeoniaOS/.github/CONTRIBUTING.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/CONTRIBUTING.zh-CN.md) 与 [`PaeoniaOS/.github/LEGAL.zh-CN.md`](https://github.com/PaeoniaOS/.github/blob/main/LEGAL.zh-CN.md)。
