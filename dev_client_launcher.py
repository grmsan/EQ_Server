"""Fail-closed launcher for the isolated local RoF2 development client."""

import hashlib
import json
import subprocess
from pathlib import Path


DEV_CLIENT_ROOT = Path(r"D:\EQ\dev\clients\RoF2-Custom")
DEV_CLIENT_EXE = "eqgame.exe"
DEV_CLIENT_HOST = "127.0.0.1:15999"
DEV_CLIENT_DLL = "dinput8.dll"
REQUIRED_MANAGED_SERVICES = ("loginserver", "world", "zone")


def _reject_redirected_components(path, label):
    path = Path(path)
    if not path.is_absolute():
        raise ValueError(f"{label} must use an absolute path")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        is_junction = getattr(current, "is_junction", None)
        if current.is_symlink() or bool(is_junction and is_junction()):
            raise ValueError(f"{label} uses a symlink or junction: {current}")


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _configured_host(path):
    section = None
    login_sections = 0
    hosts = []
    hosts_elsewhere = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        content = line.strip()
        if not content or content.startswith((";", "#")):
            continue
        if content.startswith("[") and content.endswith("]"):
            section = content[1:-1].strip().casefold()
            if section == "loginserver":
                login_sections += 1
            continue
        if "=" not in content:
            continue
        key, value = content.split("=", 1)
        if key.strip().casefold() == "host":
            (hosts if section == "loginserver" else hosts_elsewhere).append(value.strip())
    if login_sections != 1 or hosts != [DEV_CLIENT_HOST] or hosts_elsewhere:
        raise ValueError(f"eqhost.txt must contain exactly one Host={DEV_CLIENT_HOST}")


def _require_windowed_client(path):
    section = None
    defaults_sections = 0
    values = []
    values_elsewhere = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        content = line.strip()
        if not content or content.startswith((";", "#")):
            continue
        if content.startswith("[") and content.endswith("]"):
            section = content[1:-1].strip().casefold()
            if section == "defaults":
                defaults_sections += 1
            continue
        if "=" not in content:
            continue
        key, value = content.split("=", 1)
        if key.strip().casefold() == "windowedmode":
            (values if section == "defaults" else values_elsewhere).append(value.strip().casefold())
    if (
        defaults_sections != 1
        or values != ["true"] and values != ["1"]
        or values_elsewhere
    ):
        raise ValueError("eqclient.ini must set WindowedMode=TRUE or WindowedMode=1")


def validate_client_install():
    """Check only the fixed dev client files; never follows redirected paths."""
    client_root = Path(DEV_CLIENT_ROOT)
    repo_root = Path(__file__).absolute().parent
    executable = client_root / DEV_CLIENT_EXE
    eqhost = client_root / "eqhost.txt"
    eqclient_ini = client_root / "eqclient.ini"
    client_dll = client_root / DEV_CLIENT_DLL
    repo_dll = repo_root / "extras" / "eq-core-dll-main" / "bin" / "sm" / DEV_CLIENT_DLL

    for path, label in (
        (client_root, "dev client root"),
        (executable, "dev client executable"),
        (eqhost, "dev client eqhost.txt"),
        (eqclient_ini, "dev client eqclient.ini"),
        (client_dll, "dev client dinput8.dll"),
        (repo_root, "server repository root"),
        (repo_dll, "server repository dinput8.dll"),
    ):
        _reject_redirected_components(path, label)
    if not client_root.is_dir():
        raise ValueError(f"Dev client directory is missing: {client_root}")
    for path in (executable, eqhost, eqclient_ini, client_dll, repo_dll):
        if not path.is_file():
            raise ValueError(f"Required dev client file is missing: {path.name}")

    _configured_host(eqhost)
    _require_windowed_client(eqclient_ini)
    expected_hash = _sha256_file(repo_dll)
    actual_hash = _sha256_file(client_dll)
    if actual_hash != expected_hash:
        raise ValueError("Dev client dinput8.dll does not match the server repository build")
    return executable


def _local_bindings(protocol):
    # Inspect kernel socket owners without depending on a console or netstat locale.
    try:
        import psutil
    except ImportError as exc:
        raise ValueError("Install psutil to verify the dev server listeners") from exc
    try:
        connections = psutil.net_connections(kind=protocol + "4")
    except (OSError, psutil.Error) as exc:
        raise ValueError(f"Could not verify managed {protocol.upper()} endpoints") from exc
    return [
        (entry.laddr.port, entry.pid if entry.laddr.ip == "127.0.0.1" else None)
        for entry in connections
        if entry.laddr and (protocol == "udp" or entry.status == psutil.CONN_LISTEN)
    ]


def _managed_service_pids(managed_processes):
    pids = {}
    for name in REQUIRED_MANAGED_SERVICES:
        process = managed_processes.get(name)
        if process is None or process.poll() is not None:
            raise ValueError(f"Start {name} from this dev manager before launching the client")
        pids[name] = int(process.pid)
    return pids


def _verify_managed_endpoints(profile_root, pids):
    profile_root = Path(profile_root)
    eqemu = json.loads((profile_root / "eqemu_config.json").read_text(encoding="utf-8"))
    login = json.loads((profile_root / "login.json").read_text(encoding="utf-8"))
    server = eqemu["server"]
    login_tcp = int(login["general"]["listen_port"])
    login_client = int(login["client_configuration"]["sod_port"])
    world_tcp = int(server["world"]["tcp"]["port"])
    zone_low = int(server["zones"]["ports"]["low"])
    zone_high = int(server["zones"]["ports"]["high"])
    if not (1 <= zone_low <= zone_high <= 65535):
        raise ValueError("Dev zone port range is invalid")

    tcp = _local_bindings("tcp")
    udp = _local_bindings("udp")
    login_tcp_owners = {pid for port, pid in tcp if port == login_tcp}
    if login_tcp_owners != {pids["loginserver"]}:
        raise ValueError(f"Login TCP port {login_tcp} is not owned only by managed loginserver")
    login_client_owners = {pid for port, pid in udp if port == login_client}
    if login_client_owners != {pids["loginserver"]}:
        raise ValueError(f"Login UDP port {login_client} is not owned only by managed loginserver")
    world_owners = {pid for port, pid in tcp if port == world_tcp}
    if world_owners != {pids["world"]}:
        raise ValueError(f"World TCP port {world_tcp} is not owned only by managed world")
    world_udp_owners = {pid for port, pid in udp if port == 9000}
    if world_udp_owners != {pids["world"]}:
        raise ValueError("World UDP port 9000 is not owned only by managed world")
    if not any(zone_low <= port <= zone_high and pid == pids["zone"] for port, pid in udp):
        raise ValueError(f"No managed zone UDP endpoint is listening in {zone_low}-{zone_high}")


def launch_dev_client(profile_root, managed_processes, process_factory=None):
    """Validate local server ownership and launch only the custom dev client."""
    from dev_server_manager import _reject_redirected_components, validate_runtime
    from dev_preflight import check_database

    profile_root = Path(profile_root)
    _reject_redirected_components(profile_root, "dev profile root")
    validate_runtime(profile_root)
    pids = _managed_service_pids(managed_processes)
    check_database(profile_root)
    executable = validate_client_install()
    _verify_managed_endpoints(profile_root, pids)

    popen = process_factory or subprocess.Popen
    return popen([str(executable), "patchme"], cwd=str(DEV_CLIENT_ROOT))
