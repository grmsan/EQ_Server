# Database changes and recovery

## Where things belong

| Purpose | Location |
| --- | --- |
| Project migrations | [custom/](custom/) for dated SQL. Existing feature scripts also live in [bazaar_onboarding/](bazaar_onboarding/) and [item_progression/](item_progression/). |
| Server-managed updates | [Core manifest](../../common/database/database_update_manifest.cpp), [bots](../../common/database/database_update_manifest_bots.cpp) and [custom](../../common/database/database_update_manifest_custom.cpp). |
| Local recovery snapshots | D:/EQ/backups/<timestamp>/db/game.sql on this workstation. Keep private dumps outside Git and synced source folders. The built-in dump service defaults to a relative backups/ folder. |
| Vanilla comparison data | [ProjectEQ database downloads](https://db.eqemu.dev/). Record download date, checksum and schema version. Restore into a fresh, isolated instance for upstream comparisons. This seed lacks our local state. |

## Adding a change

1. Use custom/YYYY_MM_DD_short_description.sql. Document prerequisites, expected affected rows, verification queries and rollback or restore instructions. Keep credentials and private records out of SQL.
2. Check version, bots_version and custom_version in db_version. The custom binary version in common/version.h was 0 at the restart audit. Putting a file in custom/ does not register it for automatic execution. Avoid blindly applying all historical files.
3. Restore a current snapshot into a disposable instance. Test the change there, check the expected data and record the exact file checksum, order, server revision and result. Use a fresh restore to test rollback when DDL or destructive updates are involved.
4. Before promotion take a fresh verified snapshot. Keep the matching server, scripts and client version with the release record.

The Bazaar onboarding scripts are a historical capture, not a verified migration sequence. The reward script updates task 600100 but does not create that task or its activities. The vendor scripts include overlapping updates and destructive deletes; their replay order and prerequisites have not been verified. Do not apply them blindly or assume filename order is sufficient. Recover the missing task data and validate a specific sequence on a disposable restore first.

## Recovery checklist

* Identify distinct targets for game, query service, login and any content overrides. The audited configuration uses one schema for game, query service and login.
* For an all-InnoDB schema, use the matching MariaDB dump client with a single transaction, no table locks, triggers, events and routines. Avoid concurrent DDL. Verify exit status, completion marker and SHA-256.
* Use a fresh isolated server with networking and event scheduling disabled. Confirm its data directory before importing. Match the original schema charset and collation (latin1 and latin1_swedish_ci at audit time). Verify all table names, counts, version fields and representative characters before attaching a dev server.
* A logical game dump excludes MariaDB server accounts, grants and server configuration. Keep private configuration and access recovery details separately. A second independent encrypted copy is advisable before retiring originals.
