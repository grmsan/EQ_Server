# Local development server

## Choose an environment

Open [run_manager.bat](run_manager.bat) and choose **Development Setup**. The other choice opens the original installation with its existing settings. Selecting a profile does not start any game service. Use separate sessions for the two profiles. The RoF2 world connection uses UDP 9000, so stop the other world before switching. Never force a second listener onto that port.

| Component | Development location |
| --- | --- |
| CMake output | D:/EQ/dev/build |
| Game binaries, DLLs, configuration, scripts and logs | D:/EQ/dev/server |
| Dedicated MariaDB data | D:/EQ/dev/db/data |
| Game, login and query database | peq_dev on 127.0.0.1 port 13308 |
| Login endpoint for a separate RoF2 test client | 127.0.0.1:15999 |
| World and zones | TCP 19000, UDP 9000 and UDP 17000–17099 |
| Chat | UDP 17778 |

The source database was restored from the private snapshot dated 20261221-232413. It contains real accounts and characters. Keep the development tree private and out of Git. The dev profile has its own MariaDB credentials, server identity, logs and shared files. Leave the original client's login configuration alone.

## Dedicated RoF2 client (FOUND-01I)

Use **Development Setup** and start the services below. Wait for the zone to receive its port, then launch the client from the development panel. The launcher starts D:/EQ/dev/clients/RoF2-Custom/eqgame.exe with the patchme argument and that folder as its working directory. It checks the local login endpoint, windowed mode, custom DLL hash and process ownership of the game ports. The known client DLL is extras/eq-core-dll-main/bin/sm/dinput8.dll.

Sign in with a local test account and select **Local EQ Development**. Use a fresh character, confirm the expected spawn, move and open inventory, interact with a Bazaar NPC, then camp and relog to verify persistence. Do not use the live client updater or change the existing manager's EQ folder. Close the development client before shutting down the services.

The first copy uses `rtk proxy python -B tools/stage_rof2_dev.py`. It requires a new destination and records file hashes in stage-manifest.json. The game can update settings after launch. Keep personal profiles and account credentials out of source control.

The launcher uses Python's psutil package to verify which processes own the loopback listeners. If a launch is blocked, check that this panel started loginserver, world and zone, and that zone has received a port. A process can be running for several minutes before the zone finishes loading.

The loopback build uses the development profile's Argon2 mode for new login credentials. The first test found that the previous creation default used scrypt while the login configuration expected Argon2. Only the new test login was updated. Production retains its previous build defaults.

Initial validation covered 10,844 staged files, development login credential verification through the native server command, and a windowed launch through the manager. The running game loaded dinput8.dll from RoF2-Custom and used that directory as its working directory. The original installation's file inventory, sizes and modification times and the SHA-256 checks of its executable, DLL and client/host configs were unchanged.

The checked-in `tools/headless/session.h` is an unfinished experiment, not a working headless client.

## Start and stop

In the development panel choose **Start / check dev database**. Wait for the verified schema message. The database runs independently of the panel and needs no Windows service registration. For the equivalent command-line workflow from the repository root, use the following commands.

```powershell
rtk proxy pwsh -NoProfile -File tools/dev_db_start.ps1
rtk proxy python -B dev_preflight.py
rtk proxy python -B server_manager.py --profile dev
```

1. Run **shared_memory** once after restoring or changing game data. Wait for exit code 0.
2. Start **loginserver**, then **world**. Allow world to finish loading before starting **ucs** and **zone**. The panel launches one dynamic zone directly.
3. Stop zone, UCS, world and loginserver before stopping MariaDB. The panel controls the processes it launched. Closing the game manager leaves the standalone database available.

```powershell
rtk proxy pwsh -NoProfile -File tools/dev_db_stop.ps1
```

Use `rtk proxy python -B server_manager.py --profile existing` for the original setup. Keep the two profiles separate even when both databases are running. The existing manager's build and client buttons still target the original installation.

## Rebuild the development services

Stop development game processes first. The normal build defaults to the original network behavior. Use the dedicated cache with the development flag for every dev build.

```powershell
rtk proxy cmake -S . -B D:/EQ/dev/build -G "Visual Studio 17 2022" -DEQEMU_DEV_LOOPBACK=ON -DEQEMU_BUILD_LOGIN=ON -DEQEMU_BUILD_ZLIB=ON -DEQEMU_BUILD_CLIENT_FILES=OFF
rtk proxy cmake --build D:/EQ/dev/build --config RelWithDebInfo --target shared_memory loginserver world ucs zone --parallel 5
rtk proxy python -B tools/deploy_dev_binaries.py
rtk proxy python -B dev_preflight.py
```

Deploy only after a successful build. The deploy helper checks the cache flag and writes a manifest of the five executable hashes. The launcher checks these hashes before starting each service. Development listeners bind to loopback. The build skips public IP diagnostics, crash reporting and UCS Discord forwarding. This is not an outbound firewall for arbitrary quest scripts.

## Scripts and recovery

Edit [quests](quests/), [plugins](plugins/) and [lua_modules](lua_modules/) here. Their staged copies are independent. Changes in the repository do not automatically appear in the runtime. Stop dev services and copy only reviewed changes to the corresponding directory under D:/EQ/dev/server. Keep both root and nested plugin/module directories.

The initial provisioning commands are `rtk proxy python -B tools/stage_dev.py stage` and `rtk proxy python -B tools/stage_dev.py configure`. They depend on local assets, the Windows build and a provisioned dev database. Keep private configuration out of source control. See [database migrations and recovery](utils/sql/README.md) before doing any restore or SQL work.

## Verification record for FOUND-01G and FOUND-01H

* Restored all 280 InnoDB tables from the verified snapshot. Every table name and row count matched before startup, totaling 3,230,326 rows. The game user has schema privileges only on peq_dev. MariaDB uses loopback, disabled scheduled events and disabled local file import. Tested shutdown, restart, the panel's database button and the live preflight.
* Verified 18,814 stage-manifest entries and five executable hashes. The original server and login configs, manager settings, original build executables and installed client DLL had identical hashes before and after live testing.
* Ran shared_memory, loginserver, world, ucs and a dynamic zone. Repeated with Bazaar as a static zone. All observed game listeners were loopback only. Login listened on 15900, 15998 and 15999. World used TCP 19000 and UDP 9000. UCS used 17778 and zone used 17000. All four persistent processes connected to the development database. The final Bazaar boot had no quest loader errors.
* Bazaar logged 37 missing NPC faction lookups for 28 distinct IDs. All 28 were absent from npc_faction in both databases. Investigate separately before changing content. No client login, character creation, onboarding or relog test was performed.
* Rerun the Python checks with `rtk proxy python -B -m unittest discover -s tests -p 'test_*.py'`. These tests use fixtures and mocks. A live launch is a separate check and can modify the dev database.
