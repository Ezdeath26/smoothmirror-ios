#!/usr/bin/env python3
"""
Windows MSI installer builder for SmoothMirror iOS using cx_Freeze.
Outputs the .msi installer into ./installer/ and bundles the uninstaller.
Usage: python build_msi.py bdist_msi
"""

import shutil
import sys
from pathlib import Path
from cx_Freeze import Executable, setup

APP_NAME = "SmoothMirror iOS"
APP_VERSION = "1.0.0"
AUTHOR = "Ezdeath26 (https://github.com/Ezdeath26)"

ROOT_DIR = Path(__file__).resolve().parent
INSTALLER_DIR = ROOT_DIR / "installer"
INSTALLER_DIR.mkdir(parents=True, exist_ok=True)

# Keep a standalone copy of the uninstaller inside installer/
UNINSTALLER_SRC = ROOT_DIR / "uninstall_smoothmirror_ios.bat"
if UNINSTALLER_SRC.is_file():
    shutil.copy2(UNINSTALLER_SRC, INSTALLER_DIR / "uninstall_smoothmirror_ios.bat")

include_files: list[tuple[str, str]] = []
for folder in ("bin", "assets"):
    folder_path = ROOT_DIR / folder
    if folder_path.is_dir():
        include_files.append((str(folder_path), folder))

for extra_file in ("start_presets.bat", "uninstall_smoothmirror_ios.bat"):
    file_path = ROOT_DIR / extra_file
    if file_path.is_file():
        include_files.append((str(file_path), extra_file))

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
        "webbrowser",
    ],
    "includes": [
        "tkinter.ttk",
        "tkinter.scrolledtext",
        "tkinter.messagebox",
        "tkinter.filedialog",
        "PIL.Image",
        "PIL.ImageTk",
    ],
    "include_files": include_files,
    "optimize": 1,
}

# Add an "Uninstall SmoothMirror iOS" Start Menu / ProgramFiles shortcut via MSI Shortcut table
shortcut_table = [
    (
        "UninstallSmoothMirrorIOS",
        "ProgramMenuFolder",
        "Uninstall SmoothMirror iOS",
        "TARGETDIR",
        "[SystemFolder]cmd.exe",
        '/c "[TARGETDIR]uninstall_smoothmirror_ios.bat"',
        "Uninstall SmoothMirror iOS",
        None,
        None,
        None,
        None,
        "TARGETDIR",
    ),
]

msi_data = {"Shortcut": shortcut_table}

bdist_msi_options = {
    "upgrade_code": "{8B9B3F3A-7E4A-4C12-9F5B-2A8D1C4E6F01}",
    "add_to_path": False,
    "initial_target_dir": r"[ProgramFiles64Folder]\SmoothMirror iOS",
    "dist_dir": str(INSTALLER_DIR),
    "install_icon": icon_arg,
    "data": msi_data,
    "summary_data": {
        "author": AUTHOR,
        "comments": "SmoothMirror iOS — AirPlay 60-FPS Engine for iOS & iPadOS (Tested on iPhone 13)",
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
    description="SmoothMirror iOS — AirPlay 60-FPS screen-mirroring launcher for iOS & iPadOS",
    author=AUTHOR,
    options={
        "build_exe": build_exe_options,
        "bdist_msi": bdist_msi_options,
    },
    executables=executables,
)
