# Restarting EQ Server

Keep one working repository for now. Separate what runs, what ships and what is only a reference. The first milestone is a disposable Windows server that can reproduce Bazaar onboarding without touching existing player data. This plan proposes new work and leaves the THJ backlog intact.

## What belongs where

| Observed in this checkout | Recommendation |
| --- | --- |
| G_Server_Dev at ea2ec565b, origin grmsan/EQ_Server | Keep the EQEmu directory layout to simplify future merges. |
| quests/, lua_modules/ and extras/eq-core-dll-main/src/eqgame.cpp are tracked by the parent | Keep coordinated changes together. Package scripts and the optional client DLL separately. Record original source, revision if known and license before distributing. Split only when releases or maintainers become independent. |
| extras/THJServer at 5cdb04ac2 is a separate checkout with staged and unstaged changes | Preserve its index, working files and untracked files independently. Later use a sibling reference clone pinned to a known revision. A parent commit cannot preserve this work. |
| vcpkg/vcpkg-tool is another checkout. cereal, fmt, glm, libuv, recastnavigation and websocketpp are Git submodules | Keep dependency pins. Record the actual toolchain and submodule status for each build. Exclude tooling and reference trees from deployments. |
| Root eqemu_config.json is tracked. server_manager.py uses the working directory for paths and process launches | Treat the current runtime as protected until identified. Inspect config locally for secrets and rotate any exposed credentials. Replace tracked live settings with sanitized examples after establishing a private copy. Ignoring a tracked file alone will not protect it. |

## Script and client source map

Keep editing the tracked scripts in this checkout. Proposed staging layout, relative to each environment's server directory:

| Source under EQ_Server | Dev under C:/EQ/dev/server | Production under C:/EQ/prod/releases/<id>/server |
| --- | --- | --- |
| quests/ including global/, bazaar/, plugins/ and lua_modules/ | quests/ | quests/ |
| plugins/ | plugins/ | plugins/ |
| lua_modules/ | lua_modules/ | lua_modules/ |

The root config has no server.directories overrides. In common/eqemu_config.cpp and common/path_manager.cpp, nonempty quest_paths, plugin_paths and lua_module_paths arrays override the respective single-directory defaults. Launch from the staged server root and verify all three resolved path lists in startup logs. Keep both plugin trees at their original relative paths. Never link production to editable source.

The sibling ../quests is a clean, independent The-Heroes-Journey-EQEMU/quests checkout at 5885b6b. Comparing Git index entries relative to each quest root gave 8,087 identical blobs, 17 changed at matching paths, 1,735 paths unique to our server and two GitHub metadata files unique to THJ. This excludes unstaged changes. Our global/global_player.lua exists only on our side. Review upstream fixes by file and preserve the local Bazaar edits.

Avoid utils/scripts/build/linux-build.sh for this staging step. It expects a separate ProjectEQ quest checkout and links the nested plugins and lua_modules directories into the root. Here the root and nested directories are independent, with different file counts.

| Client source | Role in this workspace |
| --- | --- |
| extras/eq-core-dll-main | Server Manager builds eq-core-dll-visualstudio2022.sln and searches bin variants for dinput8.dll. Stage the selected build in the test **client** directory beside eqgame.exe. Record its hash and matching UI and script revisions. |
| ../classless-dll-main | Separate local Classless build with eqgame_dll.sln. Preserve as a candidate source of custom work. Its core_dll/eq-core-dll-main/src subtree is a separate EQ Core comparison baseline. Comparing .h, .hpp, .c, .cpp, .def and .vcxproj files against our EQ Core src found 121 identical files, 20 differing and 10 unique to our tree. |
| extras/classless-dll-main | Ignored local copy with eqgame_dll.sln. Back up independently before cleanup. |

None of these three DLL trees has a nested .git directory. Only the EQ Core source is tracked here. At inventory time the configured client's dinput8.dll matched extras/eq-core-dll-main/bin/sm/dinput8.dll by SHA-256. This identifies the installed file, without proving a running client loaded it or that today's source reproduces it.

## FOUND-01 — Prove isolation before changing behavior

**Current setup** — See [the verified Windows runtime and launch guide](DEV_SERVER.md). The development database is a private full copy of the snapshot, including account and character data. Use a sanitized copy before sharing. The existing checkout remains the production profile. The release layout below is a future proposal.

### Recovery snapshot 20261221-232413

Local private folder D:/EQ/backups/20261221-232413 on this workstation. Keep the originals until an independent recovery copy exists. See [database migrations and recovery](utils/sql/README.md) for the custom SQL location and [ProjectEQ vanilla baseline](https://db.eqemu.dev/).

* **Source** — source/ contains full Git bundles for the parent, THJ server and sibling quests, plus the parent and THJ HEAD bundles and source-backup.zip. The ZIP captures staged and unstaged diffs, status, and working files. In separate fresh repositories fetch the matching HEAD bundle, check out FETCH_HEAD, then apply each nonempty staged.diff with git apply --index and unstaged.diff with git apply. Overlay only the corresponding working_tree files. Respect deletions in the status record. Never extract over existing edits. Verification reconstructed both indexes from bundles and applied both patch layers in isolation. All 22 parent and 3 THJ working files matched byte for byte at capture. Later documentation changes are outside that snapshot.
* **Client** — dll/manifest.json covers 1,276 files including the installed dinput8.dll and three source trees. All archived hashes matched. Excluded 316 rebuildable intermediates and five intermediate PDBs. This covers the custom DLL work, not a full game installation.
* **Database** — db/game.sql is the single-transaction snapshot of the game, login and query schema. Treat the entire backup as confidential, including configuration history. This is an access-restricted local copy on one machine.
* **Restore test** — Imported game.sql into a temporary MariaDB 10.11.4 instance over a dedicated named pipe with TCP and event scheduling disabled. All 280 table names and per-table counts matched the original, totaling 3,230,326 rows. The temporary instance was shut down and removed. See restore-verification.json for counts and the SQL SHA-256. This checks restorability and counts, without comparing every column value or testing game login.

1. Preserve the dirty parent tree including utils/sql/bazaar_onboarding/ and the independent THJ work. Inventory active process paths, database targets including content and login, ports, client install and scheduled tasks. Record names only. Verify a backup restores in isolation.
2. Build the current fork in a clean worktree with its own CMake cache. Document the exact source revision and any local patches included. Stage binaries, configs, scripts, maps and required data from an explicit file list outside the synced source directory. Check for junctions to live files.
3. Add explicit launcher profiles. Resolve paths before launch and show environment, executable, working directory, database names and port ranges. Refuse missing profiles, shared writable paths, production targets in dev and conflicting ports. Check helper scripts and child processes for fallback to root settings.

| Resource | Development | Production target |
| --- | --- | --- |
| Runtime | C:/EQ/dev, editable staged scripts, separate logs and generated data | C:/EQ/prod/releases/<id>, separate persistent config, logs and data |
| Database | Disposable instance with sanitized restore, dev-only account and test logins | Separate instance and credentials, verified backups |
| Network | Local access only, distinct world identity, login, zone range, chat and admin ports | Explicit approved listeners and firewall rules |
| Client | Separate test folder with stock and DLL runs recorded separately | Versioned compatible client package |

4. Start dev alone. Verify actual connections and listeners, create a test character, zone into Bazaar, exercise onboarding, relog and run #test smoke. Confirm a dev-only edit stays isolated. Tear down, restore and repeat. Record results in the dashboard before enabling concurrent runs.
5. Promote the tested binaries and scripts by checksum with a manifest of Git SHA, client requirements, database revision and ordered SQL. Rehearse rollback on a clone with the prior package and matching database backup. Never copy dev player tables into production.

### Launcher checks before running two environments

Run `rtk proxy python tools/runtime_inventory.py eqemu_config.json` for configured ports. Append a second config path to compare database and qsdatabase host, port and schema fields. Different strings can still resolve to the same database. This checks neither active listeners nor content and login databases.

* Verify that restarting eqlaunch shuts down its zone children. Abrupt parent termination can bypass the cleanup in eqlaunch/eqlaunch.cpp.

* The existing manager now selects its checkout as working directory. The development panel uses its own staged files and live database checks. Neither manager stops external processes by image name.
* Keep world sessions mutually exclusive. Clients use fixed UDP 9000. Direct development zone launches avoid eqlaunch child ownership issues, but the existing profile still uses eqlaunch.

## FOUND-02 — Evaluate upstream in a separate worktree

Git inspection of committed history found 83 fork-only and 83 upstream-only commits since 9b3f9f356 (2025-11-20). The configured EQEmu/Server remote resolved to master at 8cc44c5c5. The merge preview reported 42 conflicting paths including CMake, database, inventory, Lua, combat, pets and spells. Local edits such as zone/aa.cpp are outside that preview.

Reproduce from the repository root with the pinned commits. The last command returns 1 when conflicts exist.

```powershell
rtk git fetch --no-tags upstream master
rtk proxy git merge-base ea2ec565b 8cc44c5c5
rtk proxy git rev-list --left-right --count ea2ec565b...8cc44c5c5
rtk proxy git merge-tree --write-tree --name-only --no-messages ea2ec565b 8cc44c5c5
```

Review the [bot crash fix](https://github.com/EQEmu/EQEmu/pull/5145) first if bots are enabled. Compare the [zone state fix](https://github.com/EQEmu/EQEmu/pull/5148) with local respawn behavior. Review native RoF2 GM tools separately for permissions and packet compatibility. Check schema and startup updates before booting any candidate. Prefer a full integration branch for long-term sync, with individual backports only for reproduced problems. Compare world, zone, shared_memory builds and smoke results against FOUND-01, including multiclass AA, pet combat and inventory with and without the DLL.

## Independent experiments after isolation

* [Spire](https://github.com/EQEmu/spire#readme) first. A spire-windows-amd64.exe exists locally, version and provenance unverified. Use a verified release in an empty folder with its own dev-only eqemu_config.json. Restrict access to localhost and allow only disposable schemas. Snapshot before first launch, inspect startup schema changes, edit one test NPC, capture the SQL difference and replay on a fresh clone.
* [Hailstone 0.7.0-beta](https://github.com/projecthailstone/hailstone-client/releases/tag/v0.7.0-beta) targets RoF2. Compare stock RoF2, stock plus DLL and Hailstone on the same test scenario. Record login, zoning, inventory, custom UI and multiclass AA separately. Assume no DLL hooks in the alternate client.
* [Gnomebrew](https://github.com/jcon321/Gnomebrew#readme) targets Mac-era TAKP. Borrow its shared GUI and headless testing design. A useful first automated test would report the last successful step from login through zone entry and logout. Protocol compatibility is unproven.
* [EQEmu projects](https://github.com/EQEmu) include zone-utilities for asset inspection and [akk-stack](https://github.com/EQEmu/akk-stack) for containerized environments. Trial the latter only after the Windows baseline works. Compare clean setup time, custom fork builds, quest reloads and restore time before adopting it.
