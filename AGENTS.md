# AGENTS.md - PaeoniaOS/PaeoniaOS

## 1. Identity & Real Status
- **Repository**: `PaeoniaOS/PaeoniaOS` (official flagship hub, declarative workspace manifests, and zero-dependency `./paeonia` CLI bootstrapper).
- **Project scope**: PaeoniaOS is **not a standalone OS**; it ports HarmonyOS and OpenHarmony to non-native hardware. Authoritative silicon platform and confirmed device counts live in `PaeoniaOS/devices/catalog/devices.json` (mirrored to `manifests/devices.toml` via `scripts/sync_manifests.py`).
- **Status**: Active production hub (`Apache-2.0`, Python 3.11+ stdlib only).

## 2. Directory Ownership & Key Symbols
- `paeonia` & `scripts/` (flat PEP 420 modules, zero `__init__.py`, zero bare `assert`, zero `sys.path` mutation):
  - `scripts/hub_safety.py`: Validation, symlink defense, atomic writes, and safe git clone commands.
  - `scripts/hub_catalog.py`: SSOT `catalog/devices.json` loader (`--catalog` / `PAEONIA_DEVICES_CATALOG` / sibling) with offline `manifests/devices.toml` fallback and `external_upstream` support.
  - `scripts/hub_planner.py`: `check_host_dependencies()`, `build_init_plan()`, `execute_init_plan()`.
  - `scripts/sync_manifests.py`: Deterministic generator (`--check` drift gate) producing `manifests/devices.toml` and `manifests/default.xml` from `PaeoniaOS/devices/catalog/devices.json`.
  - `scripts/paeonia_hub.py`: Thin CLI entrypoint (`check-deps`, `list-components`, `list-devices`, `show`, `init --dry-run|--execute`, `hygiene`).
- `manifests/components.toml`: Authoritative catalog of `PaeoniaOS/*` components and shared reuse pools (`ohos-kernel-drivers`, `mesa-ohos`, `qualcomm-common`).
- `manifests/devices.toml` & `manifests/default.xml`: Deterministically synced multi-SoC/device matrix and public-only Google `repo` manifest generated from `PaeoniaOS/devices/catalog/devices.json`.
- `Documentation/`: Bilingual `ARCHITECTURE*.md` and `PORTING-CHECKLIST*.md`.
- `tests/test_paeonia_hub.py` & `tests/test_hub_ssot.py`: Unit tests validating TOML/XML consistency, SSOT sync/drift, symlink defense, `external_upstream`, and CLI planning.

## 3. Clean-Container Verified Commands & CI Boundary
- `PYTHONDONTWRITEBYTECODE=1 python3 -O -B -m unittest discover -s tests -v`: Runs full manifest, SSOT sync, path-safety, and CLI unit test suite.
- `PYTHONDONTWRITEBYTECODE=1 python3 -O -B -m scripts.sync_manifests --check`: Verifies zero drift between sibling `PaeoniaOS/devices/catalog/devices.json` and `manifests/{devices.toml,default.xml}`.
- `./paeonia check-deps && ./paeonia list-components && ./paeonia list-devices`: Non-mutating host/catalog inspection.
- `./paeonia show xiaomi/dijun && ./paeonia init --device xiaomi/dijun --dry-run`: Offline checkout planning (defaults to `--dry-run`, public repos only).
- `./paeonia hygiene --target . --profile auto`: Thin local wrapper delegating to `PaeoniaOS/.github/scripts/hygiene_gate.py` (`--gate-repo` or `PAEONIA_ORG_GITHUB_DIR`).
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
