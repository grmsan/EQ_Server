"""Read-only checks against the dedicated local development database."""
import json
from pathlib import Path

import mysql.connector


def check_database(profile_root):
    folder = Path(profile_root).parent / "db"
    data = folder / "data"
    if not data.is_dir() or data.resolve() != data.absolute():
        raise ValueError("Dev data directory is missing or redirected")
    config = json.loads((folder / "connection.json").read_text(encoding="utf-8"))
    if not isinstance(config, dict) or not all(
        isinstance(config.get(k), str) and config[k].strip() for k in ("username", "password")
    ) or config["username"].strip().lower() == "root":
        raise ValueError("Missing dedicated development credentials")
    try:
        # Never take the network destination from an editable profile.
        with mysql.connector.connect(
            host="127.0.0.1", port=13308, database="peq_dev",
            user=config["username"], password=config["password"],
            connection_timeout=3, allow_local_infile=False,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT @@datadir, @@port, @@bind_address, @@event_scheduler, DATABASE()"
                )
                directory, port, address, events, schema = cursor.fetchone()
                if (port, address, events, schema) != (13308, "127.0.0.1", "DISABLED", "peq_dev"):
                    raise ValueError("Dev database listener or event settings do not match")
                if Path(directory).resolve() != data.resolve():
                    raise ValueError("Unexpected MariaDB data directory")
                cursor.execute("SELECT version, bots_version, custom_version FROM db_version LIMIT 1")
                version = cursor.fetchone()
                if not version:
                    raise ValueError("Missing dev database version")
                return version
    except mysql.connector.Error:
        raise ValueError("Dev database unavailable. Check tools/dev_db_start.ps1 and credentials.") from None


if __name__ == "__main__":
    from dev_server_manager import DEV_PROFILE_ROOT, validate_runtime

    validate_runtime(DEV_PROFILE_ROOT)
    print("Verified staged services and dedicated MariaDB. Schema versions", check_database(DEV_PROFILE_ROOT))
