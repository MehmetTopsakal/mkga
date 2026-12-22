"""Manage the per-user Konqueror launcher and KatePart adapter."""
import argparse
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

ASSETS = Path(__file__).parent / "assets"
STOCK = Path("/usr/share/applications/konqbrowser.desktop")
KATE = Path("/usr/lib/x86_64-linux-gnu/qt5/plugins/kf5/parts/katepart.so")


def files():
    data = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not data.is_absolute() or not re.fullmatch(r"[\w./+-]+", str(data)):
        raise ValueError("A simple absolute data directory without spaces is required.")
    # Keep KDE paths stable for existing installations.
    root = data / "konqueror-editable"
    apps = data / "applications"
    launch = str(root / "launch")
    desktop = STOCK.read_text()
    if "\nExec=konqueror\n" not in desktop:
        raise ValueError("Unrecognized Konqueror desktop entry.")
    script = (ASSETS / "launch").read_text()
    if data != Path.home() / ".local/share":
        script = script.replace("$HOME/.local/share", str(data))
    return {
        root / "plugins/kf5/parts/katepart.so": (ASSETS / "katepart.so").read_bytes(),
        root / "launch": script.encode(),
        apps / "konqueror-editable.desktop": (ASSETS / "menu.in").read_text().replace("@LAUNCH@", launch).encode(),
        apps / STOCK.name: desktop.replace("\nExec=konqueror\n", f"\nExec={launch}\n").encode(),
    }


def check_runtime():
    if platform.machine() != "x86_64" or not KATE.is_file() or not Path("/usr/bin/konqueror").is_file():
        raise ValueError("Requires Debian-style x86-64 Konqueror with Qt 5 KatePart.")
    result = subprocess.run(["ldd", ASSETS / "katepart.so"], capture_output=True,
                            text=True, env={**os.environ, "LC_ALL": "C"})
    if result.returncode or "not found" in result.stdout + result.stderr:
        raise ValueError("Missing or incompatible native libraries.\n" + result.stdout + result.stderr)


def manage(action):
    targets = files()
    existing = []
    for path, content in targets.items():
        if path.is_symlink() or (path.exists() and path.read_bytes() != content):
            raise ValueError(f"Custom file detected, leaving everything unchanged: {path}")
        if path.exists():
            existing.append(path)
    active = len(existing) == len(targets) and os.access(existing[1], os.X_OK)
    if action == "status":
        print("Enabled" if active else "Incomplete" if existing else "Disabled")
        return 0 if active else 1
    if action == "enable":
        check_runtime()
        created = []
        try:
            for path, content in targets.items():
                if path not in existing:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as stream:
                        created.append(path)
                        stream.write(content)
                if path.name == "launch":
                    path.chmod(0o755)
        except OSError:
            for path in reversed(created):
                path.unlink(missing_ok=True)
            raise
    else:
        for path in reversed(existing):
            path.unlink()
    if shutil.which("kbuildsycoca5"):
        if subprocess.run(["kbuildsycoca5"], stdout=subprocess.DEVNULL).returncode:
            print("KDE menu refresh failed. Log out and back in.", file=sys.stderr)
    print(f"{action.capitalize()}d. Close all Konqueror windows and reopen from KDE's menu.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("enable", "disable", "status"))
    try:
        return manage(parser.parse_args().action)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
