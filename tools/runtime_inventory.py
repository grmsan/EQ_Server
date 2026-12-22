#!/usr/bin/env python3
"""Summarize safe runtime settings from explicitly supplied EQEmu configs.

This tool only reads JSON files. It does not contact services or databases,
and it never prints database targets, credentials, hosts, or arbitrary values.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _nested_value(value: Any, *keys: str) -> Any:
    for key in keys:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def _port(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        result = value
    elif isinstance(value, str) and len(value.strip()) <= 5 and value.strip().isdecimal():
        result = int(value.strip())
    else:
        return None
    return result if 1 <= result <= 65535 else None


def _format_port(value: Any) -> str:
    result = _port(value)
    return str(result) if result is not None else "unknown"


def _database_target(config: dict[str, Any], name: str) -> tuple[str, int, str] | None:
    group = _nested_value(config, "server", name)
    if not isinstance(group, dict):
        return None

    host = group.get("host")
    database = group.get("db")
    port = _port(group.get("port"))
    if not isinstance(host, str) or not host.strip():
        return None
    if not isinstance(database, str) or not database.strip():
        return None
    if port is None:
        return None
    return host, port, database


def _load_config(path: Path) -> tuple[str, dict[str, Any] | None]:
    try:
        with path.open("r", encoding="utf-8") as config_file:
            config = json.load(config_file)
    except FileNotFoundError:
        return "absent", None
    except (OSError, ValueError, RecursionError):
        return "present (unreadable or invalid JSON)", None

    if not isinstance(config, dict) or not isinstance(config.get("server"), dict):
        return "present (invalid config structure)", None
    return "present", config


def _print_target_comparison(
    label: str, targets: list[tuple[str, int, str] | None], config_count: int
) -> None:
    if config_count < 2:
        result = "not compared (supply at least two configs)"
    elif any(target is None for target in targets):
        result = "unknown (one or more targets are incomplete)"
    elif all(target == targets[0] for target in targets[1:]):
        result = "same"
    else:
        result = "different"
    print(f"{label} target equality: {result}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Report known service ports and redacted database target equality "
            "from explicitly supplied config files. No services or databases "
            "are contacted."
        )
    )
    parser.add_argument(
        "configs",
        metavar="CONFIG",
        nargs="+",
        type=Path,
        help="explicit EQEmu JSON config path (supply two or more to compare targets)",
    )
    args = parser.parse_args()

    configs: list[dict[str, Any] | None] = []
    for index, path in enumerate(args.configs, start=1):
        status, config = _load_config(path)
        configs.append(config)
        print(f"Config {index}: {status}")
        if config is None:
            continue

        world_port = _nested_value(config, "server", "world", "tcp", "port")
        zone_ports = _nested_value(config, "server", "zones", "ports")
        if isinstance(zone_ports, dict):
            zone_low = _format_port(zone_ports.get("low"))
            zone_high = _format_port(zone_ports.get("high"))
        else:
            zone_low = zone_high = "unknown"
        ucs_port = _nested_value(config, "server", "ucs", "port")

        print(f"  world.tcp.port: {_format_port(world_port)}")
        print(f"  zones.ports: low={zone_low}, high={zone_high}")
        print(f"  ucs.port: {_format_port(ucs_port)}")

    for database_group in ("database", "qsdatabase"):
        targets = [
            _database_target(config, database_group) if config is not None else None
            for config in configs
        ]
        _print_target_comparison(database_group, targets, len(configs))

    return int(any(config is None for config in configs))


if __name__ == "__main__":
    raise SystemExit(main())
