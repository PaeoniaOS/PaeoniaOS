#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
"""Validation, symlink defense, atomic file writes, and safe git command builders."""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlsplit

DEVICE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*/[a-z0-9][a-z0-9._-]*$")
REPO_SLUG_RE = re.compile(r"^(?:PaeoniaOS|PaeoniaOS-Devices)/[A-Za-z0-9][A-Za-z0-9._-]*$")
REPO_URL_RE = re.compile(
    r"^https://github\.com/(?:PaeoniaOS|PaeoniaOS-Devices)/[A-Za-z0-9][A-Za-z0-9._-]*\.git$"
)
BRANCH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
FQDN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$")
CTRL_OR_WS_RE = re.compile(r"[\s\x00-\x1f\x7f]")
MIDDLE_DOTS = ("\u00b7", "\u30fb")
VALID_LAYOUTS = ("standard", "ohos-symlink")
PRIVATE_ONLY_SUFFIXES = ("-firmware", "-dev", "-private", "-overlay")
PRIVATE_ONLY_SLUGS = frozenset({"PaeoniaOS-Devices/qualcomm-common"})
FORBIDDEN_PRIVATE_TOKENS = ("paeonia-store", "paeonia-installer")


class ValidationError(ValueError):
    """Raised when a manifest entry, device identifier, URL, or path fails safety checks."""


def is_private_repo_slug(slug: str, visibility: str) -> bool:
    """Return True if a repository must be treated as private unless --include-private is set."""
    if visibility != "public":
        return True
    if slug in PRIVATE_ONLY_SLUGS:
        return True
    return slug.endswith(PRIVATE_ONLY_SUFFIXES)


def validate_device_id(device_id: str) -> str:
    """Validate '<vendor>/<codename>' and reject traversal or option-like tokens."""
    if not isinstance(device_id, str):
        raise ValidationError("Device identifier must be a string")
    value = device_id.strip()
    if (
        not value
        or value.startswith("-")
        or ".." in value
        or "\\" in value
        or not DEVICE_ID_RE.fullmatch(value)
    ):
        raise ValidationError(
            f"Invalid device identifier {device_id!r}; expected '<vendor>/<codename>'"
        )
    return value


def validate_repo_slug(slug: str) -> str:
    """Validate an organization/repository slug."""
    if not isinstance(slug, str) or not REPO_SLUG_RE.fullmatch(slug) or ".." in slug:
        raise ValidationError(f"Invalid repository slug: {slug!r}")
    return slug


def repo_slug_to_url(slug: str) -> str:
    """Convert a validated '<org>/<repo>' slug into an HTTPS Git clone URL."""
    clean = validate_repo_slug(slug)
    return validate_repo_url(f"https://github.com/{clean}.git")


def validate_repo_url(url: str) -> str:
    """Allow only HTTPS clone URLs inside PaeoniaOS or PaeoniaOS-Devices."""
    if not isinstance(url, str):
        raise ValidationError("Repository URL must be a string")
    value = url.strip()
    if (
        not value
        or value.startswith("-")
        or ".." in value
        or not REPO_URL_RE.fullmatch(value)
    ):
        raise ValidationError(f"Disallowed repository URL: {url!r}")
    return value


def validate_branch(branch: str) -> str:
    """Validate a Git branch name against option injection and path traversal."""
    if not isinstance(branch, str):
        raise ValidationError("Branch name must be a string")
    value = branch.strip()
    if (
        not value
        or value.startswith("-")
        or ".." in value
        or value.endswith("/")
        or "//" in value
        or not BRANCH_RE.fullmatch(value)
    ):
        raise ValidationError(f"Invalid Git branch name: {branch!r}")
    return value


def validate_external_upstream(obj: Any, context: str = "device") -> dict[str, str]:
    """Validate an optional federated external_upstream mapping."""
    if not isinstance(obj, dict):
        raise ValidationError(f"{context}.external_upstream must be a mapping")
    extra = sorted(set(obj.keys()) - {"org", "repo", "url", "ref", "notes"})
    if extra:
        raise ValidationError(f"{context}.external_upstream has unexpected keys: {extra}")
    result: dict[str, str] = {}
    for key in ("org", "repo"):
        val = obj.get(key)
        if not isinstance(val, str) or not val.strip() or CTRL_OR_WS_RE.search(val):
            raise ValidationError(f"{context}.external_upstream.{key} must be a non-empty token")
        if any(tok in val.lower() for tok in FORBIDDEN_PRIVATE_TOKENS):
            raise ValidationError(f"{context}.external_upstream.{key} references forbidden private repository")
        result[key] = val.strip()
    url = obj.get("url")
    if not isinstance(url, str) or not url or CTRL_OR_WS_RE.search(url):
        raise ValidationError(f"{context}.external_upstream.url must be a clean https:// URL")
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or not FQDN_RE.match(parsed.hostname):
        raise ValidationError(f"{context}.external_upstream.url must use https:// with a valid hostname")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValidationError(f"{context}.external_upstream.url must not embed credentials, query, or fragment")
    if not parsed.path or parsed.path == "/" or ".." in parsed.path.split("/"):
        raise ValidationError(f"{context}.external_upstream.url has invalid path")
    low = url.lower()
    if any(tok in low for tok in FORBIDDEN_PRIVATE_TOKENS) or low.endswith("-firmware"):
        raise ValidationError(f"{context}.external_upstream.url must not reference private/firmware repository")
    result["url"] = url
    if "ref" in obj:
        result["ref"] = validate_branch(str(obj["ref"]))
    if "notes" in obj:
        notes = obj["notes"]
        if not isinstance(notes, str) or any(ch in notes for ch in MIDDLE_DOTS):
            raise ValidationError(f"{context}.external_upstream.notes must be a clean string without middle dots")
        result["notes"] = notes
    return result


def reject_symlink_path(path: Path, label: str = "path") -> Path:
    """Reject symlink target or symlink ancestor on file/catalog access."""
    raw = Path(os.path.abspath(str(path)))
    cur = Path(raw.anchor)
    for part in raw.parts[1:]:
        cur = cur / part
        if cur.is_symlink():
            raise ValidationError(f"Symlink component rejected in {label}: {cur}")
    return raw


def resolve_safe_path(workspace_root: Path, relative_path: str) -> Path:
    """Resolve a relative path strictly inside workspace_root while blocking symlink escapes."""
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValidationError("Target relative path must be non-empty")
    if relative_path.startswith(("/", "\\", "-")) or "\\" in relative_path:
        raise ValidationError(f"Disallowed target path: {relative_path!r}")
    parts = Path(relative_path).parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        raise ValidationError(f"Path traversal rejected: {relative_path!r}")

    root_resolved = workspace_root.resolve()
    cur = root_resolved
    for part in parts[:-1]:
        cur = cur / part
        if cur.is_symlink():
            raise ValidationError(f"Symlink directory hop rejected: {relative_path!r}")
    candidate = (root_resolved / relative_path).resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError as exc:
        raise ValidationError(
            f"Target path {relative_path!r} escapes workspace {root_resolved}"
        ) from exc
    if candidate == root_resolved:
        raise ValidationError(f"Target path {relative_path!r} must be a subdirectory")
    return candidate


def atomic_write_text(
    path: Path,
    content: str,
    *,
    before_replace_hook: Callable[[Path], None] | None = None,
) -> None:
    """Atomically write UTF-8 text via sibling temporary file and roll back cleanly on failure."""
    safe_path = reject_symlink_path(path, label="atomic_write_text")
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        fd, tmp_name = tempfile.mkstemp(prefix=f".{safe_path.name}.", suffix=".tmp", dir=str(safe_path.parent))
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink()
            raise
        if before_replace_hook is not None:
            before_replace_hook(tmp_path)
        os.replace(tmp_path, safe_path)
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink()


def build_clone_command(
    url: str,
    dest: Path,
    branch: str = "main",
    depth: int | None = None,
) -> list[str]:
    """Construct a git clone argv list guarded by the '--' option terminator."""
    safe_url = validate_repo_url(url)
    safe_branch = validate_branch(branch)
    dest_str = str(dest)
    if not dest_str or dest_str.startswith("-"):
        raise ValidationError(f"Unsafe clone destination: {dest_str!r}")
    cmd = ["git", "clone", "--branch", safe_branch]
    if depth is not None:
        if not isinstance(depth, int) or depth <= 0:
            raise ValidationError(f"Invalid clone depth: {depth!r}")
        cmd.extend(["--depth", str(depth)])
    cmd.extend(["--", safe_url, dest_str])
    return cmd
