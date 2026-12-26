#!/usr/bin/env python3
"""
SmoothMirror iOS — Lightweight cross-platform AirPlay screen-mirroring launcher
for iOS & iPadOS devices, powered by UxPlay and GStreamer.

Author: Ezdeath26 (https://github.com/Ezdeath26)
Version: 1.0.0
"""

from __future__ import annotations

import platform
import shutil
import socket
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

APP_NAME = "SmoothMirror iOS"
APP_VERSION = "1.0.0"
AUTHOR_URL = "https://github.com/Ezdeath26"
FOOTER_TEXT = (
    f"{APP_NAME} · Author: {AUTHOR_URL} · Powered by UxPlay / GStreamer"
)

PRESETS: dict[str, list[str]] = {
    "360p (640x360) · 60 FPS": ["-s", "640x360", "-fps", "60"],
    "720p (1280x720) · 60 FPS": ["-s", "1280x720", "-fps", "60"],
    "1080p (1920x1080) · 60 FPS": ["-s", "1920x1080", "-fps", "60"],
}
DEFAULT_PRESET = "720p (1280x720) · 60 FPS"

THEMES = {
    "dark": {
        "bg": "#000000",
        "card": "#0D0D0D",
        "border": "#222222",
        "text": "#FFFFFF",
        "muted": "#8E8E93",
        "accent": "#0A84FF",
        "accent_hover": "#0070E0",
        "danger": "#FF453A",
        "danger_hover": "#D9382F",
        "input_bg": "#161618",
        "log_bg": "#08080A",
        "log_fg": "#D1D1D6",
        "pill_bg": "#161618",
        "toggle_text": "☀ Light Mode",
    },
    "light": {
        "bg": "#F5F5F7",
        "card": "#FFFFFF",
        "border": "#D1D1D6",
        "text": "#1C1C1E",
        "muted": "#6E6E73",
        "accent": "#0A84FF",
        "accent_hover": "#0070E0",
        "danger": "#FF453A",
        "danger_hover": "#D9382F",
        "input_bg": "#F2F2F7",
        "log_bg": "#F9F9FB",
        "log_fg": "#1C1C1E",
        "pill_bg": "#E5E5EA",
        "toggle_text": "🌙 Dark Mode",
    },
}


def get_base_dir() -> Path:
    """Return the runtime base directory (supports source, PyInstaller, cx_Freeze)."""
    if getattr(sys, "frozen", False):
        if hasattr(sys, "_MEIPASS"):
            return Path(sys._MEIPASS)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resolve_asset(filename: str) -> Path | None:
    """Locate an asset file in assets/ relative to runtime base or cwd."""
    for root in (get_base_dir(), Path.cwd()):
        candidate = root / "assets" / filename
        if candidate.is_file():
            return candidate
    return None


def get_os_label() -> str:
    """Return a clean human-readable OS name."""
    sys_name = platform.system()
    if sys_name == "Darwin":
        return "macOS"
    if sys_name == "Windows":
        return "Windows"
    return sys_name or "Unknown OS"


def get_local_ipv4() -> str:
    """Detect the host's local Wi-Fi/LAN IPv4 address without external traffic."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.settimeout(0.5)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    finally:
        sock.close()

    try:
        hostname_ip = socket.gethostbyname(socket.gethostname())
        if hostname_ip:
            return hostname_ip
    except OSError:
        pass

    return "Unavailable (Check Wi-Fi)"


def find_uxplay() -> str | None:
    """
    Locate the uxplay executable.
    On Windows: checks ./bin/uxplay.exe and ./bin/uxplay-windows.exe first,
    then falls back to shutil.which('uxplay') and shutil.which('uxplay-windows').
    On macOS/Linux: checks ./bin/uxplay then falls back to shutil.which('uxplay').
    """
    base_dir = get_base_dir()
    cwd = Path.cwd()
    if platform.system() == "Windows":
        binary_names = ("uxplay.exe", "uxplay-windows.exe")
        which_names = ("uxplay", "uxplay-windows")
    else:
        binary_names = ("uxplay",)
        which_names = ("uxplay",)

    for root in (base_dir, cwd):
        for name in binary_names:
            candidate = root / "bin" / name
            if candidate.is_file():
                return str(candidate)

    for name in which_names:
        found = shutil.which(name)
        if found:
            return found

    return None


class SmoothMirrorApp(tk.Tk):
    """Main Tkinter GUI application for SmoothMirror iOS."""

    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("680x650")
        self.minsize(600, 520)

        self.theme_name = "dark"
        self.process: subprocess.Popen[str] | None = None
        self.is_running = False
        self.logs_visible = True
        self._header_logo_img = None
        self._window_icon_img = None

        self.receiver_name_var = tk.StringVar(value=APP_NAME)
        self.preset_var = tk.StringVar(value=DEFAULT_PRESET)
        self.obs_mode_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Idle · Ready to mirror")

        self._load_app_icon()
        self._build_ui()
        self._apply_theme()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_app_icon(self) -> None:
        """Load assets/smoothmirror.ico on Windows and assets/logo.png as window icon."""
        if platform.system() == "Windows":
            ico_path = resolve_asset("smoothmirror.ico")
            if ico_path is not None:
                try:
                    self.iconbitmap(default=str(ico_path))
                except tk.TclError:
                    pass

        png_path = resolve_asset("logo.png")
        if png_path is not None:
            try:
                if Image is not None and ImageTk is not None:
                    pil_img = Image.open(png_path).convert("RGBA")
                    self._window_icon_img = ImageTk.PhotoImage(pil_img)
                else:
                    self._window_icon_img = tk.PhotoImage(file=str(png_path))
                self.iconphoto(True, self._window_icon_img)
            except Exception:
                pass

    def _load_header_logo(self) -> object | None:
        """Load and resize assets/logo.png (~38x38) for the app header."""
        png_path = resolve_asset("logo.png")
        if png_path is None or Image is None or ImageTk is None:
            return None
        try:
            pil_img = Image.open(png_path).convert("RGBA")
            resampling = getattr(Image, "Resampling", Image).LANCZOS
            pil_img = pil_img.resize((38, 38), resampling)
            self._header_logo_img = ImageTk.PhotoImage(pil_img)
            return self._header_logo_img
        except Exception:
            return None

    def _build_ui(self) -> None:
        """Construct all UI frames, cards, controls, log panel, and footer."""
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.root_frame = tk.Frame(self, padx=20, pady=16)
        self.root_frame.pack(fill=tk.BOTH, expand=True)

        # --- Header ---
        self.header_frame = tk.Frame(self.root_frame)
        self.header_frame.pack(fill=tk.X, pady=(0, 12))

        logo_img = self._load_header_logo()
        self.logo_label = tk.Label(self.header_frame, bd=0)
        if logo_img is not None:
            self.logo_label.configure(image=logo_img)
            self.logo_label.pack(side=tk.LEFT, padx=(0, 10), anchor="center")

        title_col = tk.Frame(self.header_frame)
        title_col.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.title_col = title_col

        self.title_label = tk.Label(
            title_col,
            text=APP_NAME,
            font=("Segoe UI", 20, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Display", 20, "bold"),
            anchor="w",
        )
        self.title_label.pack(anchor="w")

        self.subtitle_label = tk.Label(
            title_col,
            text=f"v{APP_VERSION} · Universal iOS & iPadOS AirPlay Receiver",
            font=("Segoe UI", 10)
            if platform.system() == "Windows"
            else ("SF Pro Text", 11),
            anchor="w",
        )
        self.subtitle_label.pack(anchor="w")

        self.theme_btn = tk.Button(
            self.header_frame,
            text=THEMES[self.theme_name]["toggle_text"],
            command=self._toggle_theme,
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            font=("Segoe UI", 9, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 11, "bold"),
        )
        self.theme_btn.pack(side=tk.RIGHT, anchor="ne")

        # --- Connection Banner Card ---
        self.banner_card = tk.Frame(
            self.root_frame, padx=16, pady=12, highlightthickness=1
        )
        self.banner_card.pack(fill=tk.X, pady=(0, 12))

        banner_top = tk.Frame(self.banner_card)
        banner_top.pack(fill=tk.X)
        self.banner_top = banner_top

        local_ip = get_local_ipv4()
        os_label = get_os_label()

        self.network_label = tk.Label(
            banner_top,
            text=f"Host OS: {os_label}   ·   Wi-Fi IPv4: {local_ip}",
            font=("Segoe UI", 10, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 11, "bold"),
            anchor="w",
        )
        self.network_label.pack(side=tk.LEFT)

        self.status_badge = tk.Label(
            banner_top,
            textvariable=self.status_var,
            font=("Segoe UI", 9, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 10, "bold"),
            padx=8,
            pady=2,
        )
        self.status_badge.pack(side=tk.RIGHT)

        self.steps_label = tk.Label(
            self.banner_card,
            text="1. Same 5 GHz Wi-Fi  →  2. Control Center  →  3. Screen Mirroring",
            font=("Segoe UI", 10)
            if platform.system() == "Windows"
            else ("SF Pro Text", 11),
            anchor="w",
            pady=4,
        )
        self.steps_label.pack(fill=tk.X, pady=(6, 0))

        # --- Controls Card ---
        self.controls_card = tk.Frame(
            self.root_frame, padx=16, pady=14, highlightthickness=1
        )
        self.controls_card.pack(fill=tk.X, pady=(0, 12))

        # Receiver Name
        self.name_label = tk.Label(
            self.controls_card,
            text="AirPlay Receiver Name",
            font=("Segoe UI", 9, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 11, "bold"),
            anchor="w",
        )
        self.name_label.pack(fill=tk.X, pady=(0, 4))

        self.name_entry = tk.Entry(
            self.controls_card,
            textvariable=self.receiver_name_var,
            relief=tk.FLAT,
            highlightthickness=1,
            font=("Segoe UI", 11)
            if platform.system() == "Windows"
            else ("SF Pro Text", 12),
        )
        self.name_entry.pack(fill=tk.X, ipady=6, pady=(0, 10))

        # Resolution & FPS Preset
        self.preset_label = tk.Label(
            self.controls_card,
            text="Resolution & Frame Rate Preset",
            font=("Segoe UI", 9, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 11, "bold"),
            anchor="w",
        )
        self.preset_label.pack(fill=tk.X, pady=(0, 4))

        self.preset_combo = ttk.Combobox(
            self.controls_card,
            textvariable=self.preset_var,
            values=list(PRESETS.keys()),
            state="readonly",
            font=("Segoe UI", 10)
            if platform.system() == "Windows"
            else ("SF Pro Text", 11),
        )
        self.preset_combo.pack(fill=tk.X, ipady=4, pady=(0, 10))

        # OBS / TikTok Live clean mode checkbox
        self.obs_check = tk.Checkbutton(
            self.controls_card,
            text="OBS / TikTok Live clean mode (fullscreen / borderless -fs)",
            variable=self.obs_mode_var,
            anchor="w",
            relief=tk.FLAT,
            highlightthickness=0,
            cursor="hand2",
            font=("Segoe UI", 10)
            if platform.system() == "Windows"
            else ("SF Pro Text", 11),
        )
        self.obs_check.pack(fill=tk.X, pady=(0, 12))

        # Action Buttons
        self.btn_row = tk.Frame(self.controls_card)
        self.btn_row.pack(fill=tk.X)

        self.start_btn = tk.Button(
            self.btn_row,
            text="▶  Start Mirroring",
            command=self.start_mirroring,
            relief=tk.FLAT,
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2",
            font=("Segoe UI", 10, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 12, "bold"),
        )
        self.start_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

        self.stop_btn = tk.Button(
            self.btn_row,
            text="■  Stop",
            command=self.stop_mirroring,
            relief=tk.FLAT,
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2",
            state=tk.DISABLED,
            font=("Segoe UI", 10, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 12, "bold"),
        )
        self.stop_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # --- Collapsible Live Log Panel ---
        self.log_header = tk.Frame(self.root_frame)
        self.log_header.pack(fill=tk.X, pady=(0, 4))

        self.log_title = tk.Label(
            self.log_header,
            text="Live Engine Logs (UxPlay / GStreamer)",
            font=("Segoe UI", 9, "bold")
            if platform.system() == "Windows"
            else ("SF Pro Text", 11, "bold"),
            anchor="w",
        )
        self.log_title.pack(side=tk.LEFT)

        self.toggle_logs_btn = tk.Button(
            self.log_header,
            text="Hide Logs",
            command=self._toggle_logs,
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=3,
            cursor="hand2",
            font=("Segoe UI", 9)
            if platform.system() == "Windows"
            else ("SF Pro Text", 10),
        )
        self.toggle_logs_btn.pack(side=tk.RIGHT)

        self.log_container = tk.Frame(
            self.root_frame, highlightthickness=1, padx=2, pady=2
        )
        self.log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.log_text = scrolledtext.ScrolledText(
            self.log_container,
            height=8,
            state=tk.DISABLED,
            relief=tk.FLAT,
            bd=0,
            wrap=tk.WORD,
            font=("Consolas", 9)
            if platform.system() == "Windows"
            else ("Menlo", 11),
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # --- Footer ---
        self.footer_label = tk.Label(
            self.root_frame,
            text=FOOTER_TEXT,
            font=("Segoe UI", 9)
            if platform.system() == "Windows"
            else ("SF Pro Text", 10),
            anchor="center",
        )
        self.footer_label.pack(fill=tk.X, side=tk.BOTTOM)

    def _apply_theme(self) -> None:
        """Apply current theme colors across all widgets."""
        t = THEMES[self.theme_name]

        self.configure(bg=t["bg"])
        self.root_frame.configure(bg=t["bg"])
        self.header_frame.configure(bg=t["bg"])
        self.logo_label.configure(bg=t["bg"])
        self.title_col.configure(bg=t["bg"])
        self.title_label.configure(bg=t["bg"], fg=t["text"])
        self.subtitle_label.configure(bg=t["bg"], fg=t["muted"])

        self.theme_btn.configure(
            text=t["toggle_text"],
            bg=t["pill_bg"],
            fg=t["text"],
            activebackground=t["border"],
            activeforeground=t["text"],
        )

        # Banner card
        self.banner_card.configure(
            bg=t["card"], highlightbackground=t["border"], highlightcolor=t["border"]
        )
        self.banner_top.configure(bg=t["card"])
        self.network_label.configure(bg=t["card"], fg=t["text"])
        self.status_badge.configure(bg=t["pill_bg"], fg=t["accent"])
        self.steps_label.configure(bg=t["card"], fg=t["muted"])

        # Controls card
        self.controls_card.configure(
            bg=t["card"], highlightbackground=t["border"], highlightcolor=t["border"]
        )
        self.name_label.configure(bg=t["card"], fg=t["text"])
        self.name_entry.configure(
            bg=t["input_bg"],
            fg=t["text"],
            insertbackground=t["text"],
            highlightbackground=t["border"],
            highlightcolor=t["accent"],
        )
        self.preset_label.configure(bg=t["card"], fg=t["text"])

        self.style.configure(
            "TCombobox",
            fieldbackground=t["input_bg"],
            background=t["pill_bg"],
            foreground=t["text"],
            bordercolor=t["border"],
            arrowcolor=t["text"],
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", t["input_bg"])],
            foreground=[("readonly", t["text"])],
            selectbackground=[("readonly", t["input_bg"])],
            selectforeground=[("readonly", t["text"])],
        )

        self.obs_check.configure(
            bg=t["card"],
            fg=t["text"],
            selectcolor=t["input_bg"],
            activebackground=t["card"],
            activeforeground=t["text"],
        )

        self.btn_row.configure(bg=t["card"])
        self.start_btn.configure(
            bg=t["accent"],
            fg="#FFFFFF",
            activebackground=t["accent_hover"],
            activeforeground="#FFFFFF",
            disabledforeground="#B0D4FF",
        )
        self.stop_btn.configure(
            bg=t["danger"],
            fg="#FFFFFF",
            activebackground=t["danger_hover"],
            activeforeground="#FFFFFF",
            disabledforeground="#FFB3AE",
        )

        # Log panel
        self.log_header.configure(bg=t["bg"])
        self.log_title.configure(bg=t["bg"], fg=t["muted"])
        self.toggle_logs_btn.configure(
            bg=t["pill_bg"],
            fg=t["text"],
            activebackground=t["border"],
            activeforeground=t["text"],
        )
        self.log_container.configure(
            bg=t["border"], highlightbackground=t["border"], highlightcolor=t["border"]
        )
        self.log_text.configure(
            bg=t["log_bg"], fg=t["log_fg"], insertbackground=t["text"]
        )

        # Footer
        self.footer_label.configure(bg=t["bg"], fg=t["muted"])

    def _toggle_theme(self) -> None:
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self._apply_theme()

    def _toggle_logs(self) -> None:
        if self.logs_visible:
            self.log_container.pack_forget()
            self.toggle_logs_btn.configure(text="Show Logs")
            self.logs_visible = False
        else:
            self.log_container.pack(
                fill=tk.BOTH, expand=True, pady=(0, 10), before=self.footer_label
            )
            self.toggle_logs_btn.configure(text="Hide Logs")
            self.logs_visible = True

    def _append_log(self, message: str) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, message.rstrip("\n") + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _set_running_state(self, running: bool) -> None:
        self.is_running = running
        if running:
            self.start_btn.configure(state=tk.DISABLED)
            self.stop_btn.configure(state=tk.NORMAL)
            self.name_entry.configure(state=tk.DISABLED)
            self.preset_combo.configure(state=tk.DISABLED)
            self.obs_check.configure(state=tk.DISABLED)
            self.status_var.set("Running · Waiting for iPhone/iPad")
        else:
            self.start_btn.configure(state=tk.NORMAL)
            self.stop_btn.configure(state=tk.DISABLED)
            self.name_entry.configure(state=tk.NORMAL)
            self.preset_combo.configure(state="readonly")
            self.obs_check.configure(state=tk.NORMAL)
            self.status_var.set("Idle · Ready to mirror")

    def start_mirroring(self) -> None:
        """Validate uxplay availability and launch AirPlay receiver subprocess."""
        if self.is_running:
            return

        uxplay_path = find_uxplay()
        if not uxplay_path:
            bin_hint = (
                "bin\\uxplay.exe or bin\\uxplay-windows.exe"
                if platform.system() == "Windows"
                else "bin/uxplay"
            )
            messagebox.showerror(
                "UxPlay Not Found",
                (
                    "Could not find the UxPlay AirPlay receiver binary.\n\n"
                    f"1. Place uxplay in: {bin_hint}\n"
                    "2. Or install UxPlay + GStreamer and ensure 'uxplay' is on your PATH.\n\n"
                    "See README.md for installation instructions."
                ),
            )
            return

        receiver_name = self.receiver_name_var.get().strip() or APP_NAME
        preset_key = self.preset_var.get()
        preset_args = PRESETS.get(preset_key, PRESETS[DEFAULT_PRESET])

        cmd = [uxplay_path, "-n", receiver_name, *preset_args]
        if self.obs_mode_var.get():
            cmd.append("-fs")

        self._append_log(f"[SmoothMirror iOS] Launching: {' '.join(cmd)}")

        popen_kwargs: dict = {
            "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT,
            "text": True,
            "bufsize": 1,
        }
        if platform.system() == "Windows" and hasattr(subprocess, "CREATE_NO_WINDOW"):
            popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

        try:
            self.process = subprocess.Popen(cmd, **popen_kwargs)
        except OSError as exc:
            self._append_log(f"[SmoothMirror iOS] Failed to start UxPlay: {exc}")
            messagebox.showerror("Launch Error", f"Failed to start UxPlay:\n{exc}")
            self.process = None
            return

        self._set_running_state(True)
        reader_thread = threading.Thread(
            target=self._stream_process_output,
            args=(self.process,),
            daemon=True,
        )
        reader_thread.start()

    def _stream_process_output(self, proc: subprocess.Popen[str]) -> None:
        """Read stdout/stderr from uxplay in a daemon thread and post to UI."""
        try:
            if proc.stdout is not None:
                for line in proc.stdout:
                    self.after(0, self._append_log, line)
        except Exception as exc:
            self.after(0, self._append_log, f"[SmoothMirror iOS] Log stream error: {exc}")
        finally:
            return_code = proc.wait()
            self.after(0, self._on_process_exit, proc, return_code)

    def _on_process_exit(self, proc: subprocess.Popen[str], return_code: int) -> None:
        if self.process is proc:
            self.process = None
            self._set_running_state(False)
            self._append_log(
                f"[SmoothMirror iOS] Receiver stopped (exit code {return_code})."
            )

    def stop_mirroring(self) -> None:
        """Cleanly terminate the active UxPlay subprocess."""
        proc = self.process
        if proc is None:
            self._set_running_state(False)
            return

        self._append_log("[SmoothMirror iOS] Stopping AirPlay receiver...")
        try:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=2)
        except OSError as exc:
            self._append_log(f"[SmoothMirror iOS] Error stopping process: {exc}")
        finally:
            self.process = None
            self._set_running_state(False)

    def _on_close(self) -> None:
        self.stop_mirroring()
        self.destroy()


def main() -> None:
    app = SmoothMirrorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
