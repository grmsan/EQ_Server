#!/usr/bin/env python3
"""Stage an isolated EQEmu development server without copying executables.

The stage command copies data/resources and Windows DLLs from a local server
tree into D:/EQ/dev/server. The configure command reads the private database
connection file from D:/EQ/dev/db/connection.json and writes loopback-only
development configurations. This tool never starts a service or prints DB
credentials.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import secrets
import shutil
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_DESTINATION = Path(r"D:\EQ\dev\server")
DEFAULT_CONNECTION = Path(r"D:\EQ\dev\db\connection.json")
DEFAULT_BINARY_DIR = Path("build/bin/RelWithDebInfo")
LOOPBACK = "127.0.0.1"
PORTS = {
    "world_tcp": 19000,
    "world_http": 19001,
    "world_telnet": 19002,
    "login_tcp": 15998,
    "login_web_api": 15999,
    "zone_low": 17000,
    "zone_high": 17099,
    "queryserv": 14500,
    "ucs": 17778,
}
EXECUTABLE_SUFFIXES = {".exe", ".com", ".bat", ".cmd", ".msi", ".ps1", ".sh"}
REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


class StageError(RuntimeError):
    """A staging input or safety check failed."""


def _load_json(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise StageError(f"{label} is missing: {path}") from exc
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise StageError(f"{label} is unreadable or invalid JSON") from exc
    if not isinstance(value, dict):
        raise StageError(f"{label} must contain a JSON object")
    return value


def _write_json(path: Path, value: dict[str, Any], *, overwrite: bool = True) -> None:
    if path.exists() and not overwrite:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    os.replace(temporary, path)


def _hash_file(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as source_file:
        while chunk := source_file.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def _is_reparse_point(path: Path, entry_stat: os.stat_result) -> bool:
    return path.is_symlink() or bool(getattr(entry_stat, "st_file_attributes", 0) & REPARSE_POINT)


def _safe_source_path(root: Path, relative: str, label: str) -> Path:
    if not relative or "\x00" in relative:
        raise StageError(f"{label} has an empty or invalid path")
    raw_path = Path(relative)
    if raw_path.is_absolute() or raw_path.drive:
        raise StageError(f"{label} must be relative to the source root")
    candidate = Path(os.path.abspath(root / raw_path))
    if not candidate.is_relative_to(root):
        raise StageError(f"{label} resolves outside the source root")
    for current in (candidate, *candidate.parents):
        if current == root.parent:
            break
        if current.exists() and _is_reparse_point(current, current.lstat()):
            raise StageError(f"{label} crosses a link or junction")
    return candidate


def _copy_file(source: Path, destination: Path, copied: dict[str, dict[str, Any]]) -> None:
    try:
        source_stat = source.lstat()
    except OSError as exc:
        raise StageError(f"Unable to inspect staged input: {source.name}") from exc
    if _is_reparse_point(source, source_stat):
        raise StageError(f"Refusing a link or junction in staged input: {source.name}")
    if not stat.S_ISREG(source_stat.st_mode):
        raise StageError(f"Refusing a non-file staged input: {source.name}")
    if source.suffix.lower() in EXECUTABLE_SUFFIXES:
        return

    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        destination_stat = destination.lstat()
        if _is_reparse_point(destination, destination_stat):
            raise StageError(f"Refusing a destination link or junction: {destination.name}")
        current_hash, current_size = _hash_file(destination)
        source_hash, source_size = _hash_file(source)
        if current_hash != source_hash or current_size != source_size:
            raise StageError(f"Refusing to replace an existing staged file: {destination.name}")
        copied[destination.as_posix()] = {"sha256": current_hash, "bytes": current_size}
        return
    shutil.copy2(source, destination, follow_symlinks=False)
    source_hash, source_size = _hash_file(source)
    destination_hash, destination_size = _hash_file(destination)
    if source_hash != destination_hash or source_size != destination_size:
        raise StageError(f"Hash verification failed for {destination.name}")
    copied[destination.as_posix()] = {
        "sha256": destination_hash,
        "bytes": destination_size,
    }


def _copy_tree(source: Path, destination: Path, copied: dict[str, dict[str, Any]]) -> None:
    try:
        source_stat = source.lstat()
    except OSError as exc:
        raise StageError(f"Unable to inspect resource directory: {source.name}") from exc
    if _is_reparse_point(source, source_stat) or not stat.S_ISDIR(source_stat.st_mode):
        raise StageError(f"Resource path is not a plain directory: {source.name}")

    destination.mkdir(parents=True, exist_ok=True)
    with os.scandir(source) as entries:
        for entry in entries:
            entry_source = Path(entry.path)
            entry_stat = entry.stat(follow_symlinks=False)
            if _is_reparse_point(entry_source, entry_stat):
                raise StageError(f"Refusing a link or junction in resource tree: {entry.name}")
            entry_destination = destination / entry.name
            if stat.S_ISDIR(entry_stat.st_mode):
                _copy_tree(entry_source, entry_destination, copied)
            elif stat.S_ISREG(entry_stat.st_mode):
                _copy_file(entry_source, entry_destination, copied)


def _ensure_plain_tree(root: Path) -> None:
    if not root.exists():
        return
    root_stat = root.lstat()
    if _is_reparse_point(root, root_stat) or not stat.S_ISDIR(root_stat.st_mode):
        raise StageError("Destination root must be a plain directory")
    with os.scandir(root) as entries:
        for entry in entries:
            entry_path = Path(entry.path)
            entry_stat = entry.stat(follow_symlinks=False)
            if _is_reparse_point(entry_path, entry_stat):
                raise StageError(f"Destination contains a link or junction: {entry.name}")
            if stat.S_ISDIR(entry_stat.st_mode):
                _ensure_plain_tree(entry_path)


def _resource_directories(source: Path, source_config: dict[str, Any]) -> list[tuple[Path, str]]:
    server = source_config.get("server", {})
    directories = server.get("directories", {}) if isinstance(server, dict) else {}
    if not isinstance(directories, dict):
        directories = {}
    requested = (
        ("maps", "Maps"),
        ("quests", "quests"),
        ("plugins", "plugins"),
        ("lua_modules", "lua_modules"),
    )
    default_source = {"maps": "Maps", "quests": "quests", "plugins": "plugins", "lua_modules": "lua_modules"}
    result: list[tuple[Path, str]] = []
    for key, destination_name in requested:
        configured = directories.get(key, default_source[key])
        if not isinstance(configured, str):
            raise StageError(f"Configured {key} directory is not a string")
        source_path = _safe_source_path(source, configured, f"{key} directory")
        if not source_path.is_dir():
            raise StageError(f"Required {key} resource directory is missing")
        result.append((source_path, destination_name))
    return result


def _configured_resource_files(source: Path, source_config: dict[str, Any]) -> list[Path]:
    server = source_config.get("server", {})
    files = server.get("files", {}) if isinstance(server, dict) else {}
    if not isinstance(files, dict):
        return []
    result: list[Path] = []
    for key, default in (
        ("spells", "spells_us.txt"),
        ("opcodes", "opcodes.conf"),
        ("mail_opcodes", "mail_opcodes.conf"),
        ("plugin.pl", "plugin.pl"),
    ):
        configured = files.get(key, default)
        if not isinstance(configured, str) or not configured:
            continue
        candidate = _safe_source_path(source, configured, f"server.files.{key}")
        if candidate.is_file():
            result.append(candidate)
    return result


def _sanitized_eqemu_template() -> dict[str, Any]:
    return {
        "server": {
            "auto_database_updates": "false",
            "database": {"host": LOOPBACK, "port": "13308", "db": "", "username": "", "password": ""},
            "qsdatabase": {"host": LOOPBACK, "port": "13308", "db": "", "username": "", "password": ""},
            "world": {
                "shortname": "eqdevlocal",
                "longname": "Local EQ Development",
                "address": LOOPBACK,
                "localaddress": LOOPBACK,
                "key": secrets.token_hex(32),
                "tcp": {"ip": LOOPBACK, "port": str(PORTS["world_tcp"])},
                "http": {"ip": LOOPBACK, "port": str(PORTS["world_http"]), "enabled": "false"},
                "telnet": {"ip": LOOPBACK, "port": str(PORTS["world_telnet"]), "enabled": "false"},
                "loginserver1": {"host": LOOPBACK, "port": str(PORTS["login_tcp"]), "account": "", "password": "", "legacy": "0"},
            },
            "zones": {"ports": {"low": str(PORTS["zone_low"]), "high": str(PORTS["zone_high"])}},
            "queryserver": {"host": LOOPBACK, "port": str(PORTS["queryserv"])},
            "ucs": {"host": LOOPBACK, "port": str(PORTS["ucs"])},
            "directories": {
                "maps": "Maps/",
                "quests": "quests/",
                "plugins": "plugins/",
                "lua_modules": "lua_modules/",
                "shared_memory": "shared_dev/",
            },
            "files": {
                "spells": "spells_us.txt",
                "opcodes": "opcodes.conf",
                "mail_opcodes": "mail_opcodes.conf",
                "plugin.pl": "plugin.pl",
            },
        }
    }


def _sanitized_login_template() -> dict[str, Any]:
    return {
        "database": {"host": LOOPBACK, "port": 13308, "db": "", "user": "", "username": "", "password": ""},
        "general": {
            "listen_ip": LOOPBACK,
            "listen_port": PORTS["login_tcp"],
            "default_loginserver_name": "local",
            "eqemu_loginserver_address": f"{LOOPBACK}:{PORTS['login_web_api']}",
        },
        "client_configuration": {
            "titanium_port": PORTS["login_tcp"],
            "sod_port": PORTS["login_web_api"],
            "larion_port": 15900,
        },
        "web_api": {"enabled": False, "listen_ip": LOOPBACK, "port": PORTS["login_web_api"]},
        "worldservers": {"unregistered_allowed": True, "show_player_count": False},
        "account": {"auto_create_accounts": True},
        "security": {"mode": 13, "allow_token_login": False},
    }


def _destination(path: Path) -> Path:
    absolute = Path(os.path.abspath(path))
    expected = Path(os.path.abspath(DEFAULT_DESTINATION))
    if os.path.normcase(str(absolute)) != os.path.normcase(str(expected)):
        raise StageError(f"Destination must be {DEFAULT_DESTINATION}")
    for current in (absolute, *absolute.parents):
        if current.exists() and _is_reparse_point(current, current.lstat()):
            raise StageError("Destination path cannot cross a link or junction")
    return absolute


def stage(source_argument: Path, destination_argument: Path, binary_argument: Path) -> int:
    source = source_argument.resolve()
    destination = _destination(destination_argument)
    binary_directory = (source / binary_argument).resolve()
    if not source.is_dir():
        raise StageError("Source root is not a directory")
    if source == destination or destination.is_relative_to(source):
        raise StageError("Destination must be separate from the source tree")
    if not binary_directory.is_relative_to(source) or not binary_directory.is_dir():
        raise StageError("Windows binary directory is missing or outside the source root")

    source_config = _load_json(source / "eqemu_config.json", "eqemu_config.json")
    _ensure_plain_tree(destination)
    destination.mkdir(parents=True, exist_ok=True)
    copied: dict[str, dict[str, Any]] = {}

    for source_directory, target_name in _resource_directories(source, source_config):
        _copy_tree(source_directory, destination / target_name, copied)
    for relative in (
        Path("perl/x64/perl/lib"),
        Path("perl/x64/perl/site/lib"),
        Path("perl/x64/perl/vendor/lib"),
    ):
        perl_source = source / relative
        if perl_source.is_dir():
            _copy_tree(perl_source, destination / relative, copied)
        else:
            raise StageError(f"Required Perl runtime directory is missing: {relative.as_posix()}")
    for source_file in _configured_resource_files(source, source_config):
        relative = source_file.relative_to(source)
        _copy_file(source_file, destination / relative, copied)
    for source_file in source.glob("patch_*.conf"):
        _copy_file(source_file, destination / source_file.name, copied)
    for source_file in source.glob("login_opcodes*.conf"):
        _copy_file(source_file, destination / source_file.name, copied)

    for dll in binary_directory.glob("*.dll"):
        _copy_file(dll, destination / dll.name, copied)

    _write_json(destination / "eqemu_config.json", _sanitized_eqemu_template(), overwrite=False)
    _write_json(destination / "login.json", _sanitized_login_template(), overwrite=False)
    (destination / "shared_dev").mkdir(parents=True, exist_ok=True)
    (destination / "logs").mkdir(parents=True, exist_ok=True)

    for path in (destination / "eqemu_config.json", destination / "login.json"):
        digest, size = _hash_file(path)
        copied[path.as_posix()] = {"sha256": digest, "bytes": size}

    manifest = {
        "schema_version": 1,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "executables_copied": False,
        "links_or_junctions_followed": False,
        "files": copied,
    }
    _write_json(destination / "stage-manifest.json", manifest)
    print(
        f"Staged {len(copied)} resource/config/DLL files into {destination}; "
        "SHA-256 checked each copied resource and DLL. No executables copied."
    )
    print("Run the configure command after D:/EQ/dev/db/connection.json is ready.")
    return 0


def refresh_login_opcodes(source_argument: Path, destination_argument: Path) -> int:
    """Copy login opcode tables to the server root and refresh their hashes."""
    source = source_argument.resolve()
    destination = _destination(destination_argument)
    _ensure_plain_tree(destination)
    opcode_directory = source
    if not opcode_directory.is_dir():
        raise StageError("Login opcode source directory is missing")

    copied: dict[str, dict[str, Any]] = {}
    for source_file in opcode_directory.glob("login_opcodes*.conf"):
        _copy_file(source_file, destination / source_file.name, copied)
    if not copied:
        raise StageError("No login opcode tables were found")

    manifest_path = destination / "stage-manifest.json"
    manifest = _load_json(manifest_path, "stage-manifest.json")
    files = manifest.get("files")
    if not isinstance(files, dict):
        raise StageError("stage-manifest.json has an invalid files section")
    files.update(copied)
    manifest["login_opcodes_refreshed_utc"] = datetime.now(timezone.utc).isoformat()
    _write_json(manifest_path, manifest)
    print(f"Staged {len(copied)} login opcode tables at the server root; SHA-256 verified.")
    return 0


def _connection_values(path: Path) -> dict[str, Any]:
    config = _load_json(path, "database connection file")
    required = ("host", "port", "db", "username", "password")
    if any(key not in config for key in required):
        raise StageError("Database connection file is missing a required field")
    host = config["host"]
    if not isinstance(host, str) or not host.strip():
        raise StageError("Database connection host is invalid")
    try:
        is_loopback = ipaddress.ip_address(host.strip()).is_loopback or host.strip().lower() == "localhost"
    except ValueError:
        is_loopback = host.strip().lower() == "localhost"
    if not is_loopback:
        raise StageError("Database connection host must be loopback")
    port = config["port"]
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise StageError("Database connection port is invalid")
    for key in ("db", "username", "password"):
        if not isinstance(config[key], str) or not config[key]:
            raise StageError(f"Database connection {key} must be non-empty")
    return {
        "host": LOOPBACK,
        "port": port,
        "db": config["db"],
        "username": config["username"],
        "password": config["password"],
    }


def _apply_connection(database: dict[str, Any], connection: dict[str, Any]) -> None:
    database.update(connection)
    database["port"] = str(connection["port"])


def _require_value(section: dict[str, Any], key: str, expected: Any, label: str) -> None:
    if section.get(key) != expected:
        raise StageError(f"{label} has an unexpected value; refusing to configure")


def _validate_staged_network_config(eqemu: dict[str, Any], login: dict[str, Any]) -> None:
    server = eqemu.get("server")
    if not isinstance(server, dict):
        raise StageError("Staged eqemu_config.json has an invalid server section")
    world = server.get("world")
    if not isinstance(world, dict):
        raise StageError("Staged eqemu_config.json is missing world settings")
    _require_value(world, "address", LOOPBACK, "world.address")
    _require_value(world, "localaddress", LOOPBACK, "world.localaddress")
    for field, expected in (("shortname", "eqdevlocal"), ("longname", "Local EQ Development")):
        _require_value(world, field, expected, f"world.{field}")
    for section_name, port_key in (("tcp", "world_tcp"), ("http", "world_http"), ("telnet", "world_telnet")):
        section = world.get(section_name)
        if not isinstance(section, dict):
            raise StageError(f"Staged eqemu_config.json is missing world.{section_name}")
        _require_value(section, "ip", LOOPBACK, f"world.{section_name}.ip")
        _require_value(section, "port", str(PORTS[port_key]), f"world.{section_name}.port")
    for section_name in ("http", "telnet"):
        _require_value(world[section_name], "enabled", "false", f"world.{section_name}.enabled")

    loginserver = world.get("loginserver1")
    if not isinstance(loginserver, dict):
        raise StageError("Staged eqemu_config.json is missing loginserver1")
    _require_value(loginserver, "host", LOOPBACK, "world.loginserver1.host")
    _require_value(loginserver, "port", str(PORTS["login_tcp"]), "world.loginserver1.port")
    _require_value(loginserver, "account", "", "world.loginserver1.account")
    _require_value(loginserver, "password", "", "world.loginserver1.password")
    if any(key.lower().startswith("loginserver") and key != "loginserver1" for key in world):
        raise StageError("Staged eqemu_config.json contains an additional loginserver target")

    zones = server.get("zones")
    ports = zones.get("ports") if isinstance(zones, dict) else None
    if not isinstance(ports, dict):
        raise StageError("Staged eqemu_config.json is missing zone ports")
    _require_value(ports, "low", str(PORTS["zone_low"]), "zones.ports.low")
    _require_value(ports, "high", str(PORTS["zone_high"]), "zones.ports.high")
    for section_name, port_key in (("queryserver", "queryserv"), ("ucs", "ucs")):
        section = server.get(section_name)
        if not isinstance(section, dict):
            raise StageError(f"Staged eqemu_config.json is missing {section_name}")
        _require_value(section, "host", LOOPBACK, f"{section_name}.host")
        _require_value(section, "port", str(PORTS[port_key]), f"{section_name}.port")
    directories = server.get("directories")
    if not isinstance(directories, dict):
        raise StageError("Staged eqemu_config.json is missing directories")
    _require_value(directories, "shared_memory", "shared_dev/", "directories.shared_memory")
    _require_value(server, "auto_database_updates", "false", "auto_database_updates")

    general = login.get("general")
    web_api = login.get("web_api")
    client_configuration = login.get("client_configuration")
    if not all(isinstance(section, dict) for section in (general, web_api, client_configuration)):
        raise StageError("Staged login.json has invalid listener sections")
    _require_value(general, "listen_ip", LOOPBACK, "login.general.listen_ip")
    _require_value(general, "listen_port", PORTS["login_tcp"], "login.general.listen_port")
    _require_value(general, "default_loginserver_name", "local", "login.general.default_loginserver_name")
    _require_value(web_api, "enabled", False, "login.web_api.enabled")
    _require_value(web_api, "listen_ip", LOOPBACK, "login.web_api.listen_ip")
    for key, expected in (("titanium_port", PORTS["login_tcp"]), ("sod_port", PORTS["login_web_api"]), ("larion_port", 15900)):
        _require_value(client_configuration, key, expected, f"login.client_configuration.{key}")


def configure(destination_argument: Path, connection_argument: Path) -> int:
    destination = _destination(destination_argument)
    _ensure_plain_tree(destination)
    connection = _connection_values(connection_argument)
    eqemu_path = destination / "eqemu_config.json"
    login_path = destination / "login.json"
    eqemu = _load_json(eqemu_path, "staged eqemu_config.json")
    login = _load_json(login_path, "staged login.json")
    _validate_staged_network_config(eqemu, login)

    server = eqemu.get("server")
    if not isinstance(server, dict):
        raise StageError("Staged eqemu_config.json has an invalid server section")
    for group in ("database", "qsdatabase"):
        database = server.get(group)
        if not isinstance(database, dict):
            raise StageError(f"Staged eqemu_config.json is missing {group}")
        _apply_connection(database, connection)
    if isinstance(server.get("content_database"), dict):
        _apply_connection(server["content_database"], connection)

    database = login.get("database")
    if not isinstance(database, dict):
        raise StageError("Staged login.json is missing its database section")
    _apply_connection(database, connection)
    database["port"] = connection["port"]
    database["user"] = connection["username"]

    _write_json(eqemu_path, eqemu)
    _write_json(login_path, login)

    manifest_path = destination / "stage-manifest.json"
    manifest = _load_json(manifest_path, "stage-manifest.json")
    files = manifest.get("files")
    if not isinstance(files, dict):
        files = {}
        manifest["files"] = files
    for path in (eqemu_path, login_path):
        digest, size = _hash_file(path)
        files[path.as_posix()] = {"sha256": digest, "bytes": size}
    manifest["configured_utc"] = datetime.now(timezone.utc).isoformat()
    _write_json(manifest_path, manifest)
    print(
        "Configured EQEmu and loginserver for loopback DB access at "
        f"{LOOPBACK}:{connection['port']}; config hashes refreshed. Credentials redacted."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    stage_parser = subparsers.add_parser("stage", help="copy resources and DLLs, never executables")
    stage_parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parent.parent)
    stage_parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)
    stage_parser.add_argument("--binary-dir", type=Path, default=DEFAULT_BINARY_DIR)

    configure_parser = subparsers.add_parser("configure", help="apply the private dev DB connection")
    configure_parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)
    configure_parser.add_argument("--connection", type=Path, default=DEFAULT_CONNECTION)

    opcode_parser = subparsers.add_parser("refresh-login-opcodes", help="copy root-level login opcode tables")
    opcode_parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parent.parent)
    opcode_parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)

    args = parser.parse_args()
    try:
        if args.command == "stage":
            return stage(args.source, args.destination, args.binary_dir)
        if args.command == "configure":
            return configure(args.destination, args.connection)
        return refresh_login_opcodes(args.source, args.destination)
    except StageError as exc:
        print(f"stage_dev: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
