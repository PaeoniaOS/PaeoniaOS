# AGENTS.md - PaeoniaOS/PaeoniaOS

## 1. Identity & Real Status
- **Repository**: `PaeoniaOS/PaeoniaOS` (official flagship hub, declarative workspace manifests, and zero-dependency `./paeonia` CLI bootstrapper).
- **Project scope**: PaeoniaOS is **not a standalone OS**; it ports HarmonyOS and OpenHarmony to non-native hardware (`16 dual-org public + 6 personal companion` repos; `11 SoCs / 15 devices`; `PaeoniaOS-Devices` has `5 public + 55 active private` repos).
- **Status**: Active production hub (`Apache-2.0`, Python 3.11+ stdlib only).

## 2. Directory Ownership & Key Symbols
- `paeonia` & `scripts/paeonia_hub.py`: Zero-dep CLI (`check-deps`, `list-components`, `list-devices`, `show`, `init --dry-run|--execute`, `build_init_plan()`, `resolve_safe_path()`).
- `manifests/components.toml`: Authoritative catalog of `PaeoniaOS/*` components and shared reuse pools (`ohos-kernel-drivers`, `mesa-ohos`, `qualcomm-common`).
- `manifests/devices.toml`: Authoritative multi-SoC and device matrix (`11 SoCs / 15 devices`, including `xiaomi/dijun`, `huawei/qingyun-l420x`, `xiaomi/dada`, `xiaomi/chopin`, and `xiaomi/tschick`).
- `manifests/default.xml`: Google `repo` manifest for syncing public repositories.
- `Documentation/`: Bilingual `ARCHITECTURE*.md` and `PORTING-CHECKLIST*.md`.
- `tests/test_paeonia_hub.py`: Unit tests validating TOML/XML consistency, path safety, and CLI planning.

## 3. Clean-Container Verified Commands & CI Boundary
- `python3 -B -m unittest discover -s tests -v`: Runs full manifest, path-safety, and CLI unit test suite.
- `./paeonia check-deps && ./paeonia list-components && ./paeonia list-devices`: Non-mutating host/catalog inspection.
- `./paeonia show xiaomi/dijun && ./paeonia init --device xiaomi/dijun --dry-run`: Offline checkout planning (defaults to `--dry-run`, public repos only).
- **CI verifies**: Reusable org hygiene & DCO 1.1 gate, `unittest` suite, and offline `--dry-run` CLI smoke checks.
- **CI does NOT verify**: Live `git clone --execute` network checkouts, private repo cloning (`--include-private`), or building synced sub-repositories.

## 4. Hard Invariants
- **DCO 1.1**: Every non-merge commit requires `Signed-off-by:` (`git commit -s`).
- **SPDX firewall**: All code in this repository is `Apache-2.0`; never copy `GPL-2.0-only` kernel code or vendor firmware here.
- **Cross-repo sync**: Keep `manifests/devices.toml`, `README.md`, `README.zh-CN.md`, `PaeoniaOS/devices/PORTING-MATRIX*.md`, and `PaeoniaOS/docs` synchronized.
- **Zero-blob & hygiene**: Zero binaries, zero clickable private repo 404 links (inline code only), zero personal `/home/<user>/` paths, zero middle dots (`U+00B7`/`U+30FB`).
- **Safe default**: `./paeonia init` must default to `--dry-run` and exclude private repos unless `--include-private` is explicitly passed.

## 5. Anti-Hallucination & Known Limits
- `./paeonia` orchestrates repository checkout plans only; it does not compile kernels, build OpenHarmony images, or unpack vendor firmware.
- `manifests/components.toml` explicitly marks `mesa-ohos` and `ohos-kernel-drivers` as `[SCAFFOLD_ONLY]` (no source code yet); do not claim compilable code there.
- `PaeoniaOS/builder` subcommands `ohos-plan` and `byof-plan` are `[PLAN_ONLY]` dry-run planners.
- All repo URLs in `scripts/paeonia_hub.py` are strictly bounded to HTTPS `PaeoniaOS` / `PaeoniaOS-Devices` slugs with `--` option terminators.

## 6. PR Discipline
- Keep PRs in `Draft` until `unittest`, `./paeonia` smoke checks, and bilingual README/manifest sync are complete.
- Never write bare GitHub user handles or org-team mentions in commits, PR bodies, or docs.
- Preserve Scheme 1 single-maintainer `.github/CODEOWNERS`; never switch it to an org-team entry.
