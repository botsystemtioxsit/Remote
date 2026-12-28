"""Where things live and what differs between Linux and Windows.

Everything that depends on the operating system is gathered here, so the rest
of the program asks instead of guessing.
"""

import os
import subprocess
import sys

IS_WINDOWS = os.name == "nt"
FROZEN = bool(getattr(sys, "frozen", False))          # packed into Phonecast.exe

# A black console window must not flash when a helper (adb) is started.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) if IS_WINDOWS else 0


def app_dir():
    """Folder of Phonecast.exe (packed) or of the repository (from source)."""
    if FROZEN:
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def config_dir():
    if IS_WINDOWS:
        base = os.environ.get("APPDATA") or os.path.expanduser("~\\AppData\\Roaming")
        return os.path.join(base, "Phonecast")
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "phonecast")


def data_dir():
    if IS_WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~\\AppData\\Local")
        return os.path.join(base, "Phonecast")
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "phonecast")


def log_path():
    if IS_WINDOWS:
        return os.path.join(data_dir(), "phonecast.log")
    base = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return os.path.join(base, "phonecast", "phonecast.log")


def resource_dir(name):
    """Folder with files shipped next to the code (profiles...)."""
    candidates = []
    if FROZEN:
        candidates.append(os.path.join(getattr(sys, "_MEIPASS", app_dir()), name))
        candidates.append(os.path.join(app_dir(), name))
    candidates.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), name))
    for path in candidates:
        if os.path.isdir(path):
            return path
    return candidates[-1]


def redirect_output_to_log():
    """A windowed .exe has no console: keep what the program prints in a log file."""
    if sys.stderr is not None and sys.stdout is not None and sys.stderr.isatty():
        return
    try:
        path = log_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.exists(path) and os.path.getsize(path) > 1_000_000:
            os.replace(path, path + ".old")
        log = open(path, "a", encoding="utf-8", errors="replace", buffering=1)
    except OSError:
        return
    import time
    log.write("=== %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
    sys.stdout = sys.stderr = log


QUIT_EVENT = "GhostShell.Plugin.Quit.phonecast-windows"


def start_quit_watcher(on_quit, name=QUIT_EVENT):
    """Ghost Shell Launcher asks the program to close (before an update) by
    setting this named Windows event. Returns the thread, or None elsewhere."""
    if not IS_WINDOWS:
        return None
    import ctypes
    import threading
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateEventW.restype = ctypes.c_void_p
    kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    handle = kernel32.CreateEventW(None, False, False, name)
    if not handle:
        return None

    def wait():
        while True:
            if kernel32.WaitForSingleObject(handle, 0xFFFFFFFF) == 0:
                on_quit()
                return
            return  # failed or abandoned: stop watching

    t = threading.Thread(target=wait, daemon=True, name="quit-event")
    t.start()
    return t
