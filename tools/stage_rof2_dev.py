#!/usr/bin/env python3
"""Create a clean, isolated local RoF2 development client copy.

The installed client remains read-only. This stages game assets, the installed
custom dinput8.dll, safe UI assets and scripts into D:/EQ/dev/clients/RoF2-Custom.
Personal client state, launchers, macros, logs and source login/server settings
are omitted. The staged client points at the local development login listener.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
from pathlib import Path
from typing import Any


DEFAULT_SOURCE = Path(r"D:\Rof2")
DEFAULT_DESTINATION = Path(r"D:\EQ\dev\clients\RoF2-Custom")
LOOPBACK_LOGIN = "127.0.0.1:15999"
REVIEWED_ROOT_SETTINGS = (Path("defaults.ini"), Path("eqlsClient.ini"))
REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)

SKIP_DIRECTORY_NAMES = {
    ".vs",
    "backup",
    "logs",
    "screenshots",
    "userdata",
    "launchpad.libs",
    "mq",
    "macroquest",
    "eqlsplayerdata",
    "voicechat",
    "edge",
}
SKIP_SUFFIXES = {
    ".bak",
    ".log",
    ".mac",
    ".cfg",
    ".conf",
    ".config",
    ".json",
    ".bat",
    ".cmd",
    ".ps1",
    ".lnk",
    ".url",
    ".reg",
    ".old",
    ".rtf",
    ".m3u",
}
UI_ASSET_SUFFIXES = {".xml", ".tga", ".dds", ".jpg", ".jpeg", ".png", ".bmp", ".txt"}
SCRIPT_SUFFIXES = {".lua", ".py", ".js", ".ahk", ".vbs"}
SCRIPT_DENY_PATTERNS = (
    re.compile(r"auto.?login|login.?server|loginname|password", re.IGNORECASE),
    re.compile(
        r"https?://|webhook|socket|smtp|sendmail|sendpacket|requests\.|urllib\.request|"
        r"httpclient|curl\b|wget\b|winhttp|internetopen",
        re.IGNORECASE,
    ),
    re.compile(r"\.mac\b|\bmacro\b", re.IGNORECASE),
)


class StageError(RuntimeError):
    """A staging input or safety check failed."""


def _is_reparse_point(path: Path, entry_stat: os.stat_result) -> bool:
    return path.is_symlink() or bool(
        getattr(entry_stat, "st_file_attributes", 0) & REPARSE_POINT
    )


def _ensure_plain_path(path: Path, *, allow_missing: bool) -> None:
    """Reject junctions and symlinks in any existing component of a path."""
    absolute = Path(os.path.abspath(path))
    chain = [absolute, *absolute.parents]
    for component in reversed(chain):
        if not component.exists():
            if allow_missing:
                continue
            raise StageError(f"Required path is missing: {component}")
        try:
            component_stat = component.lstat()
        except OSError as exc:
            raise StageError("Unable to inspect a staging path") from exc
        if _is_reparse_point(component, component_stat):
            raise StageError(f"Refusing a link or junction in staging path: {component}")


def _hash_file(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as source_file:
        while chunk := source_file.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def _safe_ui_file(relative: Path) -> bool:
    suffix = relative.suffix.lower()
    if suffix in UI_ASSET_SUFFIXES:
        return True
    # All UI INIs can contain per-character/server state, so they are omitted.
    return False


def _script_is_safe(source: Path) -> bool:
    try:
        contents = source.read_text(encoding="utf-8", errors="ignore")
    except OSError as exc:
        raise StageError(f"Unable to inspect script: {source.name}") from exc
    return not any(pattern.search(contents) for pattern in SCRIPT_DENY_PATTERNS)


def _should_copy_file(relative: Path, source: Path) -> bool:
    name = relative.name.casefold()
    suffix = relative.suffix.lower()
    parent_parts = tuple(part.casefold() for part in relative.parts[:-1])

    if name.startswith("launchpad") or name in {"eqhost.txt", "eqclient.ini"}:
        return False
    if not parent_parts and relative in REVIEWED_ROOT_SETTINGS:
        return True
    if suffix in SKIP_SUFFIXES:
        return False
    if suffix == ".ini":
        return "uifiles" in parent_parts and _safe_ui_file(relative)
    if "uifiles" in parent_parts and not _safe_ui_file(relative):
        return False
    if suffix in SCRIPT_SUFFIXES and "scripts" in parent_parts:
        return _script_is_safe(source)
    if suffix in {".exe", ".com", ".msi", ".sh"}:
        # The game binary is part of the installed client; helper tools,
        # launchers, installers and alternate test clients are not.
        return relative.parent == Path(".") and name == "eqgame.exe"
    return True


def _copy_file(source: Path, destination: Path, relative: Path, manifest: dict[str, Any]) -> int:
    try:
        source_stat = source.lstat()
    except OSError as exc:
        raise StageError(f"Unable to inspect staged file: {relative}") from exc
    if _is_reparse_point(source, source_stat) or not stat.S_ISREG(source_stat.st_mode):
        raise StageError(f"Refusing a link or non-file staged input: {relative}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise StageError(f"Refusing to overwrite an existing staged file: {relative}")
    shutil.copy2(source, destination, follow_symlinks=False)

    source_hash, source_size = _hash_file(source)
    destination_hash, destination_size = _hash_file(destination)
    if (source_hash, source_size) != (destination_hash, destination_size):
        raise StageError(f"SHA-256 verification failed for {relative}")
    manifest[relative.as_posix()] = {"sha256": destination_hash, "bytes": destination_size}
    return destination_size


def _copy_tree(
    source_root: Path,
    source_dir: Path,
    destination_root: Path,
    manifest: dict[str, Any],
    counts: dict[str, int],
) -> int:
    total_bytes = 0
    with os.scandir(source_dir) as entries:
        for entry in entries:
            source = Path(entry.path)
            relative = source.relative_to(source_root)
            entry_stat = entry.stat(follow_symlinks=False)
            if _is_reparse_point(source, entry_stat):
                raise StageError(f"Refusing a link or junction in source tree: {relative}")
            if stat.S_ISDIR(entry_stat.st_mode):
                if source.name.casefold() in SKIP_DIRECTORY_NAMES:
                    continue
                total_bytes += _copy_tree(
                    source_root, source, destination_root, manifest, counts
                )
            elif stat.S_ISREG(entry_stat.st_mode):
                if not _should_copy_file(relative, source):
                    counts["excluded"] += 1
                    continue
                total_bytes += _copy_file(
                    source, destination_root / relative, relative, manifest
                )
                counts["copied"] += 1
            else:
                counts["excluded"] += 1
    return total_bytes


def _write_generated_file(path: Path, contents: str, relative: str, manifest: dict[str, Any]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise StageError(f"Refusing to overwrite generated client setting: {relative}")
    path.write_text(contents, encoding="ascii", newline="\n")
    digest, size = _hash_file(path)
    manifest[relative] = {"sha256": digest, "bytes": size}
    return size


def _generated_eqclient_ini() -> str:
    return (
        "[Defaults]\n"
        "WindowedMode=TRUE\n"
        "LockWindows=FALSE\n"
        "VideoMode=0\n"
        "WindowedModeXOffset=0\n"
        "WindowedModeYOffset=0\n"
        "RestoredWidth=1024\n"
        "RestoredHeight=768\n"
        "\n"
        "[VideoMode]\n"
        "Width=1024\n"
        "Height=768\n"
        "FullscreenRefreshRate=0\n"
        "FullscreenBitsPerPixel=32\n"
        "WindowedWidth=1024\n"
        "WindowedHeight=768\n"
    )


def stage(source_argument: Path, destination_argument: Path) -> int:
    source = Path(os.path.abspath(source_argument))
    destination = Path(os.path.abspath(destination_argument))
    expected_parent = Path(os.path.abspath(DEFAULT_DESTINATION.parent))

    if not source.is_dir():
        raise StageError(f"Installed client source is missing: {source}")
    if destination != DEFAULT_DESTINATION and not destination.is_relative_to(expected_parent):
        raise StageError(f"Destination must be within {expected_parent}")
    if source == destination or source.is_relative_to(destination) or destination.is_relative_to(source):
        raise StageError("Source and destination must be separate trees")
    _ensure_plain_path(source, allow_missing=False)
    _ensure_plain_path(destination.parent, allow_missing=True)
    if destination.exists():
        raise StageError(f"Destination already exists; refusing to overwrite it: {destination}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    _ensure_plain_path(destination.parent, allow_missing=False)
    destination.mkdir()

    manifest_files: dict[str, Any] = {}
    counts = {"copied": 0, "excluded": 0}
    try:
        total_bytes = _copy_tree(source, source, destination, manifest_files, counts)
        generated = _write_generated_file(
            destination / "eqclient.ini",
            _generated_eqclient_ini(),
            "eqclient.ini",
            manifest_files,
        )
        total_bytes += generated
        generated = _write_generated_file(
            destination / "eqhost.txt",
            f"[LoginServer]\nHost={LOOPBACK_LOGIN}\n",
            "eqhost.txt",
            manifest_files,
        )
        total_bytes += generated
        manifest_path = destination / "stage-manifest.json"
        payload = {
            "source": str(source),
            "destination": str(destination),
            "files": manifest_files,
            "summary": {
                "copied_files": counts["copied"] + 2,
                "excluded_files": counts["excluded"],
                "verified_bytes": total_bytes,
                "sha256_verified": True,
            },
        }
        manifest_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="ascii"
        )
    except Exception:
        # Keep all source data untouched; a failed new stage is clearly marked
        # partial and can be reviewed or removed by its owner.
        raise

    print(
        f"Staged {counts['copied'] + 2} files ({total_bytes:,} bytes); "
        f"verified each copied/generated file with SHA-256. Excluded "
        f"{counts['excluded']} files. Destination: {destination}"
    )
    print("eqhost.txt targets 127.0.0.1:15999; eqclient.ini is windowed at 1024x768.")
    print("No client or launcher was started.")
    return 0


def add_reviewed_settings(source_argument: Path, destination_argument: Path) -> int:
    """Add the two reviewed client data INIs to an already completed stage."""
    source = Path(os.path.abspath(source_argument))
    destination = Path(os.path.abspath(destination_argument))
    expected_source = Path(os.path.abspath(DEFAULT_SOURCE))
    expected_destination = Path(os.path.abspath(DEFAULT_DESTINATION))
    if source != expected_source or destination != expected_destination:
        raise StageError("Reviewed settings may only be added to the default RoF2 stage")
    _ensure_plain_path(source, allow_missing=False)
    _ensure_plain_path(destination, allow_missing=False)
    if not destination.is_dir():
        raise StageError("The RoF2 destination is not a directory")

    manifest_path = destination / "stage-manifest.json"
    manifest_stat = manifest_path.lstat()
    if _is_reparse_point(manifest_path, manifest_stat) or not stat.S_ISREG(manifest_stat.st_mode):
        raise StageError("The staged manifest is not a plain file")
    try:
        payload = json.loads(manifest_path.read_text(encoding="ascii"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise StageError("The staged manifest is unreadable or invalid") from exc
    if payload.get("source") != str(source) or payload.get("destination") != str(destination):
        raise StageError("The staged manifest does not match this source and destination")
    files = payload.get("files")
    if not isinstance(files, dict):
        raise StageError("The staged manifest has an invalid files section")

    # Keep this command safe for a stage created by an earlier revision of the
    # tool: remove prohibited directory content and any unreviewed UI INIs.
    for relative_text in tuple(files):
        relative = Path(relative_text)
        excluded_directory = any(
            part.casefold() in SKIP_DIRECTORY_NAMES for part in relative.parts[:-1]
        )
        excluded_ui_ini = (
            "uifiles" in tuple(part.casefold() for part in relative.parts[:-1])
            and relative.suffix.lower() == ".ini"
        )
        if excluded_directory or excluded_ui_ini:
            staged_file = destination / relative
            if staged_file.exists():
                staged_stat = staged_file.lstat()
                if _is_reparse_point(staged_file, staged_stat) or not stat.S_ISREG(staged_stat.st_mode):
                    raise StageError(f"Refusing to remove a linked excluded file: {relative}")
                staged_file.unlink()
            files.pop(relative_text)
    for directory in sorted(destination.rglob("*"), key=lambda path: len(path.parts), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()

    for relative in REVIEWED_ROOT_SETTINGS:
        source_file = source / relative
        destination_file = destination / relative
        source_stat = source_file.lstat()
        if _is_reparse_point(source_file, source_stat) or not stat.S_ISREG(source_stat.st_mode):
            raise StageError(f"Reviewed setting is not a plain file: {relative}")
        if destination_file.exists():
            destination_stat = destination_file.lstat()
            if _is_reparse_point(destination_file, destination_stat) or not stat.S_ISREG(destination_stat.st_mode):
                raise StageError(f"Staged reviewed setting is not a plain file: {relative}")
            source_hash, source_size = _hash_file(source_file)
            destination_hash, destination_size = _hash_file(destination_file)
            if (source_hash, source_size) != (destination_hash, destination_size):
                raise StageError(f"Refusing to replace a different staged setting: {relative}")
        else:
            destination_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_file, destination_file, follow_symlinks=False)
        digest, size = _hash_file(destination_file)
        source_digest, source_size = _hash_file(source_file)
        if (digest, size) != (source_digest, source_size):
            raise StageError(f"SHA-256 verification failed for reviewed setting: {relative}")
        files[relative.as_posix()] = {"sha256": digest, "bytes": size}

    summary = payload.setdefault("summary", {})
    summary["copied_files"] = len(files)
    summary["verified_bytes"] = sum(
        entry.get("bytes", 0) for entry in files.values() if isinstance(entry, dict)
    )
    summary["sha256_verified"] = True
    temporary = manifest_path.with_name(manifest_path.name + ".tmp")
    if temporary.exists():
        raise StageError("A temporary stage manifest already exists; refusing to overwrite it")
    temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="ascii")
    os.replace(temporary, manifest_path)
    print("Added and SHA-256 verified defaults.ini and eqlsClient.ini in the staged manifest.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)
    parser.add_argument(
        "--add-reviewed-settings",
        action="store_true",
        help="add defaults.ini and eqlsClient.ini to an existing default stage",
    )
    args = parser.parse_args()
    try:
        if args.add_reviewed_settings:
            return add_reviewed_settings(args.source, args.destination)
        return stage(args.source, args.destination)
    except (OSError, StageError, ValueError) as exc:
        print(f"stage_rof2_dev: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
