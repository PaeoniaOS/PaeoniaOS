**English** | [简体中文](SECURITY.zh-CN.md)

# Security Policy

## Scope & Hardware `Fail-Closed` Guarantee

PaeoniaOS preserves Linux kernel memory protections (`KCFI`, `PAC/BTI`, `PAN`), mandatory access control (`SELinux Enforcing=1` via Day-0 or staged enforcement with `neverallow == 0`), and hardware `Fail-Closed` behavior for biometrics and keystore (`HUKS` / `UserAuth` never return forged success tokens when hardware TEE verification is unavailable).

Within `PaeoniaOS/PaeoniaOS`, the `./paeonia` workspace bootstrapper enforces strict device-identifier validation, workspace-bounded path resolution, allowlisted HTTPS repository URLs, and `--` Git argument termination to prevent path traversal and option injection.

## Reporting a Vulnerability

Please report security bugs in `PaeoniaOS` or `PaeoniaOS-Devices` open-source code (such as IPC bounds checks, path traversal or command injection in workspace/package tools, SELinux policy regressions, or accidental PII exposure) via **GitHub Private Vulnerability Reporting** on the affected repository (`Security -> Advisories -> Report a vulnerability`).
