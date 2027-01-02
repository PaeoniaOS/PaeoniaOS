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
from urllib.parse import unquote, urlsplit

DEVICE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*/[a-z0-9][a-z0-9._-]*$")
REPO_SLUG_RE = re.compile(r"^(?:PaeoniaOS|PaeoniaOS-Devices)/[A-Za-z0-9][A-Za-z0-9._-]*$")
REPO_URL_RE = re.compile(
    r"^https://github\.com/(?:PaeoniaOS|PaeoniaOS-Devices)/[A-Za-z0-9][A-Za-z0-9._-]*\.git$"
)
BRANCH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
FQDN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$")
CTRL_RE = re.compile(r"[\x00-\x1f\x7f]")
CTRL_OR_WS_RE = re.compile(r"[\s\x00-\x1f\x7f]")
MIDDLE_DOTS = ("\u00b7", "\u30fb")
VALID_LAYOUTS = ("standard", "ohos-symlink")
PRIVATE_ONLY_SUFFIXES = ("-firmware", "-dev", "-private", "-overlay")
PRIVATE_ONLY_SLUGS = frozenset({"PaeoniaOS-Devices/qualcomm-common"})
PRIVATE_REPO_NAMES = frozenset({"qualcomm-common"})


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


def _is_private_repo_segment(segment: str) -> bool:
    clean = segment.strip().lower()
    while clean.endswith(".git"):
        clean = clean[:-4]
    if not clean:
        return False
    return clean in PRIVATE_REPO_NAMES or clean.endswith(PRIVATE_ONLY_SUFFIXES)


def _url_references_private_repo(parsed_path: str) -> bool:
    norm_path = parsed_path.lower().rstrip("/")
    if norm_path.endswith(".git"):
        norm_path = norm_path[:-4]
    segments = [seg for seg in norm_path.split("/") if seg]
    return any(_is_private_repo_segment(seg) for seg in segments)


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
        if (
            not isinstance(val, str)
            or not val.strip()
            or CTRL_OR_WS_RE.search(val)
            or any(ch in val for ch in MIDDLE_DOTS)
            or "/" in val
            or "\\" in val
            or ".." in val
        ):
            raise ValidationError(f"{context}.external_upstream.{key} must be a clean non-empty token")
        if key == "repo" and _is_private_repo_segment(val):
            raise ValidationError(f"{context}.external_upstream.{key} references private/firmware repository")
        result[key] = val.strip()
    url = obj.get("url")
    if (
        not isinstance(url, str)
        or not url
        or CTRL_OR_WS_RE.search(url)
        or any(ch in url for ch in MIDDLE_DOTS)
        or "\\" in url
        or "?" in url
        or "#" in url
    ):
        raise ValidationError(f"{context}.external_upstream.url must be a clean https:// URL")
    parsed = urlsplit(url)
    decoded_path = unquote(parsed.path)
    if parsed.scheme != "https" or not parsed.hostname or not FQDN_RE.match(parsed.hostname):
        raise ValidationError(f"{context}.external_upstream.url must use https:// with a valid hostname")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValidationError(f"{context}.external_upstream.url must not embed credentials, query, or fragment")
    if (
        not decoded_path
        or decoded_path.rstrip("/") == ""
        or ".." in parsed.path.split("/")
        or ".." in decoded_path.split("/")
    ):
        raise ValidationError(f"{context}.external_upstream.url has invalid path")
    if _url_references_private_repo(decoded_path):
        raise ValidationError(f"{context}.external_upstream.url must not reference private/firmware repository")
    result["url"] = url
    if "ref" in obj:
        raw_ref = obj["ref"]
        if (
            not isinstance(raw_ref, str)
            or any(ch in raw_ref for ch in MIDDLE_DOTS)
            or "@{" in raw_ref
            or raw_ref.endswith((".", ".lock"))
        ):
            raise ValidationError(f"{context}.external_upstream.ref is invalid: {raw_ref!r}")
        result["ref"] = validate_branch(raw_ref)
    if "notes" in obj:
        notes = obj["notes"]
        if not isinstance(notes, str) or CTRL_RE.search(notes) or any(ch in notes for ch in MIDDLE_DOTS):
            raise ValidationError(f"{context}.external_upstream.notes must be a clean string without control chars or middle dots")
        result["notes"] = notes
    return result


def _relative_parts_within_root(root: Path, path: Path, label: str) -> tuple[Path, Path]:
    root_lex = Path(os.path.abspath(str(root)))
    root_res = root.resolve(strict=False)
    if path.is_absolute():
        cand_lex = Path(os.path.normpath(os.path.abspath(str(path))))
        for base in (root_res, root_lex):
            try:
                return root_res, cand_lex.relative_to(base)
            except ValueError:
                continue
        raise ValidationError(f"{label} escapes root {root_res}: {path}")
    cand_lex = Path(os.path.normpath(str(root_res / path)))
    try:
        return root_res, cand_lex.relative_to(root_res)
    except ValueError as exc:
        raise ValidationError(f"{label} escapes root {root_res}: {path}") from exc


def reject_symlink_path(path: Path, label: str = "path", *, root: Path | None = None) -> Path:
    """Reject symlink target (or all in-root symlink segments when root is bounded)."""
    if "\x00" in str(path):
        raise ValidationError(f"NUL byte forbidden in {label}: {path!r}")
    if root is not None:
        root_res, rel = _relative_parts_within_root(root, path, label)
        cur = root_res
        for part in rel.parts:
            if part in ("", ".", ".."):
                raise ValidationError(f"Unsafe path component in {label}: {path}")
            cur = cur / part
            if cur.is_symlink():
                raise ValidationError(f"Symlink component rejected in {label}: {cur}")
        try:
            cur.resolve(strict=False).relative_to(root_res)
        except ValueError as exc:
            raise ValidationError(f"{label} escapes root {root_res}: {path}") from exc
        return cur
    raw = Path(os.path.abspath(str(path)))
    if raw.is_symlink():
        raise ValidationError(f"Symlink target rejected in {label}: {raw}")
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
    root: Path | None = None,
    before_replace_hook: Callable[[Path], None] | None = None,
) -> None:
    """Atomically write UTF-8 text via sibling temporary file and roll back cleanly on failure."""
    safe_path = reject_symlink_path(path, label="atomic_write_text", root=root)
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
