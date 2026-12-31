import subprocess
import sys
from pathlib import Path


def downloads_dir():
    fallback = Path.home() / "Downloads"
    try:
        if sys.platform == "win32":
            import os
            import winreg
            key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
                value, _ = winreg.QueryValueEx(handle, "{374DE290-123F-4565-9164-39C4925E467B}")
            return Path(os.path.expandvars(value))
        if sys.platform.startswith("linux"):
            found = subprocess.run(["xdg-user-dir", "DOWNLOAD"], capture_output=True,
                                   text=True, timeout=5).stdout.strip()
            if found and Path(found) != Path.home():
                return Path(found)
    except (OSError, subprocess.SubprocessError):
        pass
    return fallback