"""Write a double-click launcher (naparimer.bat) for the current environment."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def desktop_folder() -> Path:
    """The user's Desktop (follows OneDrive/redirected Desktops on Windows)."""
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            # CSIDL_DESKTOPDIRECTORY = 0x10
            if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0 and buf.value:
                return Path(buf.value)
        except Exception:
            pass
    return Path.home() / "Desktop"


def conda_root(prefix: Path) -> Path | None:
    """Base conda install for this environment, if it is a conda environment."""
    if not (prefix / "conda-meta").is_dir():
        return None
    exe = os.environ.get("CONDA_EXE")
    if exe and (Path(exe).parent.parent / "Scripts" / "activate.bat").exists():
        return Path(exe).parent.parent
    if prefix.parent.name.lower() == "envs":  # <root>\envs\<name>
        root = prefix.parent.parent
        if (root / "Scripts" / "activate.bat").exists():
            return root
    if (prefix / "Scripts" / "activate.bat").exists():  # the base environment itself
        return prefix
    return None


def launcher_text(prefix: Path) -> str:
    root = conda_root(prefix)
    lines = ["@echo off", f"rem Opens napari with naparimer from the environment {prefix}"]
    if root is not None:
        lines += [f'call "{root}\\Scripts\\activate.bat" "{prefix}"']
    lines += [
        f'"{prefix}\\Scripts\\naparimer.exe" %*',
        "if errorlevel 1 (",
        "  echo napari exited with an error.",
        "  pause",
        ")",
    ]
    return "\r\n".join(lines) + "\r\n"


def make_shortcut(folder: str | os.PathLike | None = None, name: str = "naparimer.bat") -> Path:
    """Write the launcher into `folder` (default: the Desktop) and return its path."""
    target = Path(folder) if folder else desktop_folder()
    target.mkdir(parents=True, exist_ok=True)
    path = target / name
    with open(path, "w", newline="") as f:
        f.write(launcher_text(Path(sys.prefix)))
    return path
