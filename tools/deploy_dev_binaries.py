"""Deploy only the locally built, loopback-only EQEmu services to the dev runtime."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile


ROOT = Path("D:/EQ/dev")
SERVICES = ("shared_memory", "loginserver", "world", "zone", "ucs")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def deploy(root):
    build = root / "build"
    runtime = root / "server"
    binaries = build / "bin" / "RelWithDebInfo"
    for folder in (root, build, binaries, runtime):
        if not folder.is_dir() or folder.resolve() != folder.absolute():
            raise ValueError(f"Expected a local directory without redirects: {folder}")
    cache = (build / "CMakeCache.txt").read_text(encoding="utf-8").splitlines()
    if "EQEMU_DEV_LOOPBACK:BOOL=ON" not in cache:
        raise ValueError("Dev deployment requires -DEQEMU_DEV_LOOPBACK=ON")
    manifest = {}
    for service in SERVICES:
        src = binaries / (service + ".exe")
        if not src.is_file() or src.resolve() != src.absolute():
            raise ValueError(f"Missing or redirected build output: {src}")
        manifest[src.name] = digest(src)
    with tempfile.TemporaryDirectory(dir=runtime) as tmp:
        stage = Path(tmp)
        for name, expected in manifest.items():
            shutil.copy2(binaries / name, stage / name)
            if digest(stage / name) != expected:
                raise OSError(f"Failed to verify {name}")
        index = "dev-binaries.json"
        (stage / index).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        # Publish the manifest last. A partial update fails manager validation.
        for name in [*manifest, index]:
            os.replace(stage / name, runtime / name)
    print(f"Verified and staged {len(manifest)} development executables in {runtime}")


if __name__ == "__main__":
    deploy(ROOT)
