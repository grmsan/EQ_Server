"""Isolated, fail-closed controls for the local EQEmu dev server profile."""

import hashlib
import json
import os
import socket
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from pathlib import PurePosixPath, PureWindowsPath
import tkinter as tk
from tkinter import messagebox, ttk


DEV_PROFILE_ROOT = Path(r"D:\EQ\dev\server")
DEV_PROCESS_NAMES = ("shared_memory", "loginserver", "world", "ucs", "zone")
DEV_BINARY_NAMES = tuple(f"{name}.exe" for name in DEV_PROCESS_NAMES)
EXPECTED_DATABASE = {"host": "127.0.0.1", "port": 13308, "db": "peq_dev"}
EXPECTED_LOGIN_SERVER = {"host": "127.0.0.1", "port": 15998}


def _read_json(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{Path(path).name} must contain a JSON object")
    return value


def _database_identity(database, user_key, label, require_integer_port=False):
    if not isinstance(database, dict):
        raise ValueError(f"{label} database settings are missing")
    if require_integer_port and type(database.get("port")) is not int:
        raise ValueError(f"{label} database port must be a JSON integer")
    try:
        port = int(database.get("port"))
    except (TypeError, ValueError):
        raise ValueError(f"{label} database port must be numeric")

    host = str(database.get("host", "")).strip()
    db_name = str(database.get("db", "")).strip()
    username = str(database.get(user_key, "")).strip()
    password = database.get("password")
    if (host, port, db_name) != (
        EXPECTED_DATABASE["host"],
        EXPECTED_DATABASE["port"],
        EXPECTED_DATABASE["db"],
    ):
        raise ValueError(f"{label} must target 127.0.0.1:13308 / peq_dev")
    if not username or username.casefold() == "root":
        raise ValueError(f"{label} must use a non-root database user")
    if not isinstance(password, str) or not password:
        raise ValueError(f"{label} database password is missing")
    return host, port, db_name, username, password


def _is_link_or_junction(path):
    path = Path(path)
    try:
        is_junction = getattr(path, "is_junction", None)
        return path.is_symlink() or bool(is_junction and is_junction())
    except OSError:
        return False


def _reject_redirected_components(path, label):
    path = Path(path)
    if not path.is_absolute():
        raise ValueError(f"{label} must use an absolute profile path")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        if _is_link_or_junction(current):
            raise ValueError(f"{label} uses a symlink or junction: {current}")


def _validate_local_runtime_paths(value, profile_root, path=""):
    path_tokens = ("path", "dir", "directory", "folder", "file", "sharedmemory", "quest", "lua", "perl")
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = "".join(ch for ch in str(key).casefold() if ch.isalnum())
            child_path = f"{path}.{key}" if path else str(key)
            is_path_setting = any(token in normalized for token in path_tokens)
            if is_path_setting and isinstance(child, str) and child.strip():
                raw = child.strip()
                posix_path = PurePosixPath(raw.replace("\\", "/"))
                windows_path = PureWindowsPath(raw)
                if (
                    posix_path.is_absolute()
                    or windows_path.is_absolute()
                    or windows_path.drive
                    or windows_path.root
                    or ".." in posix_path.parts
                ):
                    raise ValueError(f"{child_path} redirects outside the dev profile")
                target = profile_root / Path(*posix_path.parts)
                _reject_redirected_components(target, child_path)
            _validate_local_runtime_paths(child, profile_root, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _validate_local_runtime_paths(child, profile_root, f"{path}[{index}]")


def _reject_content_database_overrides(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = "".join(ch for ch in str(key).casefold() if ch.isalnum())
            child_path = f"{path}.{key}" if path else str(key)
            content_database_key = "content" in normalized and any(
                token in normalized for token in ("database", "db", "connection")
            )
            content_object_with_db = normalized == "content" and isinstance(child, dict) and any(
                any(token in "".join(ch for ch in str(nested_key).casefold() if ch.isalnum()) for token in ("database", "db"))
                for nested_key in child
            )
            if content_database_key or content_object_with_db:
                raise ValueError(f"Additional content database override is not allowed ({child_path})")
            _reject_content_database_overrides(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_content_database_overrides(child, f"{path}[{index}]")


def validate_dev_database(profile_root):
    """Require every server DB setting to match the dev connection input."""
    profile_root = Path(profile_root)
    _reject_redirected_components(profile_root, "dev profile root")
    connection_path = profile_root.parent / "db" / "connection.json"
    config_path = profile_root / "eqemu_config.json"
    login_path = profile_root / "login.json"
    for label, path in (
        ("connection.json", connection_path),
        ("eqemu_config.json", config_path),
        ("login.json", login_path),
    ):
        _reject_redirected_components(path, label)
    connection = _read_json(connection_path)
    _reject_content_database_overrides(connection)
    connection_identity = _database_identity(connection, "username", "connection.json")

    eqemu_config = _read_json(config_path)
    _reject_content_database_overrides(eqemu_config)
    _validate_local_runtime_paths(eqemu_config, profile_root)
    server = eqemu_config.get("server")
    if not isinstance(server, dict):
        raise ValueError("eqemu_config.json is missing server settings")
    if _database_identity(server.get("database"), "username", "eqemu_config.json server.database") != connection_identity:
        raise ValueError("eqemu_config.json server.database does not match db/connection.json")
    if _database_identity(server.get("qsdatabase"), "username", "eqemu_config.json server.qsdatabase") != connection_identity:
        raise ValueError("eqemu_config.json server.qsdatabase does not match db/connection.json")

    world = server.get("world")
    loginserver = world.get("loginserver1") if isinstance(world, dict) else None
    if not isinstance(loginserver, dict):
        raise ValueError("eqemu_config.json is missing server.world.loginserver1")
    try:
        login_port = int(loginserver.get("port"))
    except (TypeError, ValueError):
        raise ValueError("server.world.loginserver1 port must be numeric")
    if (str(loginserver.get("host", "")).strip(), login_port) != (
        EXPECTED_LOGIN_SERVER["host"], EXPECTED_LOGIN_SERVER["port"]
    ):
        raise ValueError("world must use only loginserver 127.0.0.1:15998")
    for key in world:
        if key.startswith("loginserver") and key != "loginserver1":
            raise ValueError(f"Additional world login server is not allowed ({key})")

    login_root = _read_json(login_path)
    _reject_content_database_overrides(login_root)
    _validate_local_runtime_paths(login_root, profile_root)
    login_identity = _database_identity(
        login_root.get("database"), "user", "login.json", require_integer_port=True
    )
    if connection_identity != login_identity:
        raise ValueError("login.json database settings do not match db/connection.json")
    general = login_root.get("general")
    client_configuration = login_root.get("client_configuration")
    web_api = login_root.get("web_api")
    if not isinstance(general, dict) or type(general.get("listen_port")) is not int or general["listen_port"] != 15998:
        raise ValueError("login.json general.listen_port must be the JSON integer 15998")
    if (
        not isinstance(client_configuration, dict)
        or type(client_configuration.get("sod_port")) is not int
        or client_configuration["sod_port"] != 15999
    ):
        raise ValueError("login.json client_configuration.sod_port must be the JSON integer 15999")
    if not isinstance(web_api, dict) or web_api.get("enabled") is not False:
        raise ValueError("login.json web_api.enabled must be false")
    if general.get("default_loginserver_name") != "local":
        raise ValueError("login.json default_loginserver_name must be local")
    security = login_root.get("security")
    if not isinstance(security, dict) or type(security.get("mode")) is not int or security["mode"] != 13:
        raise ValueError("login.json security.mode must be the JSON integer 13")
    for port_name, expected_port in (("titanium_port", 15998), ("sod_port", 15999), ("larion_port", 15900)):
        if type(client_configuration.get(port_name)) is not int or client_configuration[port_name] != expected_port:
            raise ValueError(f"login.json client_configuration.{port_name} must be the JSON integer {expected_port}")
    return True


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_dev_binaries(profile_root):
    """Require the complete staged binary manifest to match files in server/."""
    profile_root = Path(profile_root)
    _reject_redirected_components(profile_root, "dev profile root")
    manifest_path = profile_root / "dev-binaries.json"
    _reject_redirected_components(manifest_path, "dev-binaries.json")
    manifest = _read_json(manifest_path)
    if set(manifest) != set(DEV_BINARY_NAMES):
        missing = sorted(set(DEV_BINARY_NAMES) - set(manifest))
        extra = sorted(set(manifest) - set(DEV_BINARY_NAMES))
        parts = []
        if missing:
            parts.append("missing " + ", ".join(missing))
        if extra:
            parts.append("unexpected " + ", ".join(extra))
        raise ValueError("dev-binaries.json entries must be exactly the staged services (" + "; ".join(parts) + ")")

    hashes = {}
    for filename in DEV_BINARY_NAMES:
        expected = manifest.get(filename)
        if not isinstance(expected, str) or len(expected) != 64 or any(ch not in "0123456789abcdef" for ch in expected):
            raise ValueError(f"dev-binaries.json has an invalid SHA-256 for {filename}")
        binary_path = profile_root / filename
        _reject_redirected_components(binary_path, filename)
        if not binary_path.is_file():
            raise ValueError(f"Staged executable is missing: {binary_path}")
        actual = _sha256_file(binary_path)
        if actual != expected:
            raise ValueError(f"Staged executable hash mismatch: {filename}")
        hashes[filename] = actual
    return hashes


def validate_runtime(profile_root):
    from tools.stage_dev import StageError, _sanitized_eqemu_template, _validate_staged_network_config

    validate_dev_database(profile_root)
    validate_dev_binaries(profile_root)
    eqemu = _read_json(profile_root / "eqemu_config.json")
    login = _read_json(profile_root / "login.json")
    try:
        _validate_staged_network_config(eqemu, login)
    except StageError as exc:
        raise ValueError(str(exc)) from exc
    template = _sanitized_eqemu_template()["server"]
    for key in ("directories", "files"):
        if eqemu["server"].get(key) != template[key]:
            raise ValueError(f"Dev {key} must use the isolated staging layout")


def is_udp_port_in_use(port):
    """Check whether the UDP port is already owned on this host."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        sock.bind(("0.0.0.0", int(port)))
        return False
    except OSError:
        return True
    finally:
        sock.close()


class DevServerManagerApp(tk.Tk):
    """A narrow manager for binaries staged directly in the dev server root."""

    def __init__(self, profile_root=DEV_PROFILE_ROOT):
        super().__init__()
        self.profile_root = Path(profile_root)
        self.settings_path = self.profile_root / ".server_manager_dev_settings.json"
        self.manager_log_path = self.profile_root / "logs" / "server_manager_dev.log"
        self.processes = {}
        self.process_buttons = {}
        self.status_labels = {}
        self._poll_job = None
        self._db_start = None

        self.title("EQEmu Dev Server Manager — DEV / peq_dev")
        self.geometry("680x610")
        self.minsize(610, 555)
        self._load_window_settings()
        self._build_widgets()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.refresh_profile_status()
        self._poll_job = self.after(1000, self._poll_processes)

    def _load_window_settings(self):
        try:
            _reject_redirected_components(self.profile_root, "dev profile root")
            _reject_redirected_components(self.settings_path, "dev manager settings")
            settings = _read_json(self.settings_path)
            geometry = settings.get("geometry")
            if isinstance(geometry, str) and geometry:
                self.geometry(geometry)
        except (OSError, ValueError, json.JSONDecodeError):
            pass

    def _save_window_settings(self):
        if not self.profile_root.is_dir():
            return
        try:
            _reject_redirected_components(self.settings_path, "dev manager settings")
            self.profile_root.mkdir(parents=True, exist_ok=True)
            temp_path = self.settings_path.with_suffix(".tmp")
            _reject_redirected_components(temp_path, "dev manager temporary settings")
            temp_path.write_text(json.dumps({"geometry": self.geometry()}, indent=2) + "\n", encoding="utf-8")
            os.replace(temp_path, self.settings_path)
        except (OSError, ValueError) as exc:
            self._log(f"Could not save dev manager settings: {exc}")

    def _log(self, message):
        line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
        if hasattr(self, "log_text"):
            self.log_text.configure(state="normal")
            self.log_text.insert("end", line + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        if self.profile_root.is_dir():
            try:
                _reject_redirected_components(self.manager_log_path, "dev manager log")
                self.manager_log_path.parent.mkdir(parents=True, exist_ok=True)
                with self.manager_log_path.open("a", encoding="utf-8") as stream:
                    stream.write(line + "\n")
            except OSError:
                pass

    def _build_widgets(self):
        outer = ttk.Frame(self, padding=12)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Development server profile", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        ttk.Label(outer, text=str(self.profile_root)).pack(anchor="w", pady=(2, 8))
        database = ttk.Frame(outer)
        database.pack(fill="x", pady=(0, 8))
        self.db_status = tk.StringVar(value="Database checked before each launch")
        ttk.Label(database, textvariable=self.db_status).pack(side="left")
        self.db_button = ttk.Button(database, text="Start / check dev database", command=self.start_database)
        self.db_button.pack(side="right")

        gate = ttk.LabelFrame(outer, text="Safety checks", padding=8)
        gate.pack(fill="x", pady=(0, 8))
        self.profile_status = tk.StringVar(value="Checking profile files...")
        ttk.Label(gate, textvariable=self.profile_status, wraplength=550, justify="left").pack(anchor="w")

        services = ttk.LabelFrame(outer, text="Managed dev services", padding=8)
        services.pack(fill="x", pady=(0, 8))
        ttk.Label(services, text="Only PIDs launched by this window can be stopped. Zone runs directly.").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 5)
        )
        for row, name in enumerate(DEV_PROCESS_NAMES, start=1):
            ttk.Label(services, text=name).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
            state = tk.StringVar(value="Stopped")
            self.status_labels[name] = state
            ttk.Label(services, textvariable=state, width=18).grid(row=row, column=1, sticky="w", pady=2)
            action = "Run Once" if name == "shared_memory" else "Start"
            start = ttk.Button(services, text=action, command=lambda n=name: self.start_process(n))
            start.grid(row=row, column=2, padx=(0, 4), pady=2)
            self.process_buttons[name] = {"start": start}
            stop = ttk.Button(services, text="Stop", command=lambda n=name: self.stop_process(n), state="disabled")
            stop.grid(row=row, column=3, pady=2)
            self.process_buttons[name]["stop"] = stop
        services.grid_columnconfigure(4, weight=1)

        client = ttk.LabelFrame(outer, text="Local development client", padding=8)
        client.pack(fill="x", pady=(0, 8))
        self.client_status = tk.StringVar(value="Requires managed loginserver, world, and zone")
        ttk.Label(client, textvariable=self.client_status, wraplength=430, justify="left").pack(
            side="left", fill="x", expand=True
        )
        self.client_button = ttk.Button(
            client,
            text="Launch windowed RoF2 dev client",
            command=self.launch_dev_client,
            state="disabled",
        )
        self.client_button.pack(side="right", padx=(8, 0))

        self.log_text = tk.Text(outer, height=8, wrap="word", state="disabled")
        self.log_text.pack(fill="both", expand=True)

    def _refresh_client_button(self, profile_valid=True):
        if not profile_valid:
            self.client_button.configure(state="disabled")
            self.client_status.set("Blocked: dev server profile safety checks failed")
            return
        missing = [
            name for name in ("loginserver", "world", "zone")
            if self.processes.get(name) is None or self.processes[name].poll() is not None
        ]
        if missing:
            self.client_button.configure(state="disabled")
            self.client_status.set("Requires managed running services: " + ", ".join(missing))
            return
        self.client_button.configure(state="normal")
        self.client_status.set("Dev client files, managed endpoints, and live DB are checked on launch")

    def launch_dev_client(self):
        try:
            from dev_client_launcher import launch_dev_client

            process = launch_dev_client(self.profile_root, self.processes)
        except (OSError, ValueError, json.JSONDecodeError, KeyError) as exc:
            self._log(f"Dev client launch blocked: {exc}")
            self.client_status.set(f"Blocked: {exc}")
            messagebox.showerror("Dev client launch blocked", str(exc), parent=self)
            self.refresh_profile_status()
            return
        self.client_status.set(f"Started windowed dev client (PID {process.pid})")
        self._log(f"Started windowed RoF2 dev client (PID {process.pid})")

    def start_database(self):
        if self._db_start is not None:
            return
        script = Path(__file__).resolve().parent / "tools" / "dev_db_start.ps1"
        try:
            validate_dev_database(self.profile_root)
            self._db_start = subprocess.Popen(
                ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(script)],
                cwd=str(script.parent), creationflags=subprocess.CREATE_NO_WINDOW,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except (OSError, ValueError) as exc:
            self._log(f"Dev database start blocked. {exc}")
            return
        self.db_status.set("Checking MariaDB on port 13308…")
        self.db_button.configure(state="disabled")

    def validate_profile(self):
        if not self.profile_root.is_dir():
            raise ValueError(f"Dev profile root does not exist: {self.profile_root}")
        validate_runtime(self.profile_root)
        for relative in (
            "shared_dev",
            "quests",
            "plugins",
            "Maps",
            "logs",
            "lua_modules",
            "perl/x64/perl/bin",
            "perl/x64/perl/lib",
            "perl/x64/perl/site/lib",
            "perl/x64/perl/vendor/lib",
        ):
            runtime_path = self.profile_root / relative
            _reject_redirected_components(runtime_path, f"dev runtime path {relative}")
            if not runtime_path.is_dir() and relative in {"shared_dev", "quests", "plugins", "Maps", "lua_modules"}:
                raise ValueError(f"Missing runtime directory: {relative}")
            if runtime_path.exists() and not runtime_path.is_dir():
                raise ValueError(f"Dev runtime path is not a directory: {relative}")

    def refresh_profile_status(self):
        try:
            self.validate_profile()
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self.profile_status.set(f"BLOCKED: {exc}")
            for buttons in self.process_buttons.values():
                buttons["start"].configure(state="disabled")
            self._refresh_client_button(profile_valid=False)
            return False

        port_busy = is_udp_port_in_use(9000)
        self.profile_status.set(
            "Ready: all DB configs match db/connection.json at 127.0.0.1:13308 / peq_dev; "
            "world uses loginserver 127.0.0.1:15998; "
            "all staged executable hashes match dev-binaries.json; "
            + ("UDP 9000 is busy (world start blocked)." if port_busy else "UDP 9000 is available.")
        )
        for name, buttons in self.process_buttons.items():
            proc = self.processes.get(name)
            running = proc is not None and proc.poll() is None
            blocked_by_port = name == "world" and port_busy
            buttons["start"].configure(state="disabled" if running or blocked_by_port else "normal")
        self._refresh_client_button()
        return True

    def _build_child_environment(self):
        env = os.environ.copy()
        for name in ("LSPX", "PERL5OPT", "PERL5LIB", "LUA_PATH", "LUA_CPATH"):
            env.pop(name, None)
        perl_root = self.profile_root / "perl" / "x64" / "perl"
        perl_libraries = (
            perl_root / "lib",
            perl_root / "site" / "lib",
            perl_root / "vendor" / "lib",
        )
        env["PERL5LIB"] = ";".join(str(path) for path in perl_libraries)
        lua_modules = self.profile_root / "lua_modules"
        # Quests import both "commands/foo" and "lua_modules/commands/foo".
        env["LUA_PATH"] = ";".join(str(base / pattern)
                                   for base in (self.profile_root, lua_modules)
                                   for pattern in ("?.lua", "?/init.lua"))
        env["LC_ALL"] = "C"
        env["LUA_CPATH"] = str(lua_modules / "?.dll")
        path_parts = [str(self.profile_root), str(perl_root / "bin")]
        if env.get("PATH"):
            path_parts.append(env["PATH"])
        env["PATH"] = os.pathsep.join(path_parts)
        return env

    def _is_process_running_system(self, name):
        if sys.platform != "win32":
            return False
        result = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {name}.exe"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            return None
        output = (result.stdout or "").casefold()
        if "no tasks are running" in output:
            return False
        return f"{name}.exe".casefold() in output

    def _validate_start(self, name):
        if name not in DEV_PROCESS_NAMES:
            raise ValueError("Unknown dev service")
        self.validate_profile()
        try:
            from dev_preflight import check_database
            check_database(self.profile_root)
        except Exception as exc:
            raise ValueError(f"Live dev database preflight failed: {exc}") from exc
        if name == "world" and is_udp_port_in_use(9000):
            raise ValueError("UDP port 9000 is in use; world start is blocked")
        running_elsewhere = self._is_process_running_system(name)
        if running_elsewhere is None:
            raise ValueError(f"Could not verify whether {name}.exe is already running")
        if running_elsewhere:
            raise ValueError(f"{name}.exe is already running outside this dev manager; it was left untouched")
        return self.profile_root / f"{name}.exe"

    def start_process(self, name):
        current = self.processes.get(name)
        if current is not None and current.poll() is None:
            self._log(f"{name} is already managed by this dev manager (PID {current.pid}).")
            return
        try:
            exe_path = self._validate_start(name)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self._log(f"Start blocked for {name}: {exc}")
            messagebox.showerror("Dev start blocked", str(exc), parent=self)
            self.refresh_profile_status()
            return

        env = self._build_child_environment()
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
        try:
            proc = subprocess.Popen([str(exe_path)], cwd=str(self.profile_root), env=env, creationflags=flags)
        except OSError as exc:
            self._log(f"Failed to start {name}: {exc}")
            return
        self.processes[name] = proc
        self._update_process_state(name, True)
        self._log(f"Started dev {name} (PID {proc.pid}) from {exe_path}")

    def stop_process(self, name):
        proc = self.processes.get(name)
        if proc is None:
            return
        try:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)
        except OSError as exc:
            self._log(f"Could not stop managed {name}: {exc}")
        self.processes.pop(name, None)
        self._update_process_state(name, False)
        self._log(f"Stopped managed dev {name} (PID {proc.pid})")

    def _update_process_state(self, name, running):
        if name in self.status_labels:
            self.status_labels[name].set("Running (managed)" if running else "Stopped")
        buttons = self.process_buttons.get(name, {})
        if "start" in buttons:
            buttons["start"].configure(state="disabled" if running else "normal")
        if "stop" in buttons:
            buttons["stop"].configure(state="normal" if running else "disabled")

    def _poll_processes(self):
        if self._db_start is not None and self._db_start.poll() is not None:
            self._db_start = None
            self.db_button.configure(state="normal")
            try:
                from dev_preflight import check_database
                version = check_database(self.profile_root)
                self.db_status.set(f"MariaDB verified on 13308 · schema {version[0]}")
            except (OSError, ValueError) as exc:
                self.db_status.set("Database unavailable")
                self._log(str(exc))
            self.refresh_profile_status()
        for name, proc in list(self.processes.items()):
            if proc.poll() is not None:
                self.processes.pop(name, None)
                self._update_process_state(name, False)
                self._log(f"{name} exited with code {proc.returncode}")
        self._refresh_client_button()
        self._poll_job = self.after(1000, self._poll_processes)

    def on_closing(self):
        self._save_window_settings()
        if self.processes and not messagebox.askyesno(
            "Stop managed dev services?",
            "This will stop only processes launched by this dev manager. Continue?",
            parent=self,
        ):
            return
        for name in reversed(list(self.processes)):
            self.stop_process(name)
        if self._poll_job is not None:
            try:
                self.after_cancel(self._poll_job)
            except tk.TclError:
                pass
        self.destroy()
