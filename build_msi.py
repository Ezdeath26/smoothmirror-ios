#!/usr/bin/env python3
"""
Windows MSI installer builder for SmoothMirror iOS using cx_Freeze.
Usage: python build_msi.py bdist_msi
"""

import sys
from pathlib import Path
from cx_Freeze import Executable, setup

APP_NAME = "SmoothMirror iOS"
APP_VERSION = "1.0.0"
AUTHOR = "Ezdeath26 (https://github.com/Ezdeath26)"

ROOT_DIR = Path(__file__).resolve().parent
INSTALLER_DIR = ROOT_DIR / "installer"
INSTALLER_DIR.mkdir(parents=True, exist_ok=True)

include_files: list[tuple[str, str]] = []
for folder in ("bin", "assets"):
    folder_path = ROOT_DIR / folder
    if folder_path.is_dir():
        include_files.append((str(folder_path), folder))

if (ROOT_DIR / "start_presets.bat").is_file():
    include_files.append((str(ROOT_DIR / "start_presets.bat"), "start_presets.bat"))

icon_file = ROOT_DIR / "assets" / "smoothmirror.ico"
icon_arg = str(icon_file) if icon_file.is_file() else None

build_exe_options = {
    "packages": [
        "tkinter",
        "PIL",
        "socket",
        "subprocess",
        "threading",
        "shutil",
        "platform",
    ],
    "includes": ["tkinter.ttk", "tkinter.scrolledtext", "tkinter.messagebox", "PIL.Image", "PIL.ImageTk"],
    "include_files": include_files,
    "optimize": 1,
}

bdist_msi_options = {
    "upgrade_code": "{8B9B3F3A-7E4A-4C12-9F5B-2A8D1C4E6F01}",
    "add_to_path": False,
    "initial_target_dir": r"[ProgramFiles64Folder]\SmoothMirror iOS",
    "dist_dir": str(INSTALLER_DIR),
    "install_icon": icon_arg,
    "summary_data": {
        "author": AUTHOR,
        "comments": "Lightweight AirPlay screen-mirroring launcher for iOS & iPadOS",
    },
}

base = "Win32GUI" if sys.platform == "win32" else None

executables = [
    Executable(
        script="smoothmirror_ios.py",
        base=base,
        target_name="SmoothMirror iOS.exe",
        icon=icon_arg,
        shortcut_name="SmoothMirror iOS",
        shortcut_dir="DesktopFolder",
    )
]

if len(sys.argv) == 1:
    sys.argv.append("bdist_msi")

setup(
    name=APP_NAME,
    version=APP_VERSION,
    description="SmoothMirror iOS — AirPlay screen-mirroring launcher for iOS & iPadOS",
    author=AUTHOR,
    options={
        "build_exe": build_exe_options,
        "bdist_msi": bdist_msi_options,
    },
    executables=executables,
)
