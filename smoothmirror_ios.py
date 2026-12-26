#!/usr/bin/env python3
"""
SmoothMirror iOS — Dark Cyan HUD AirPlay 60-FPS Screen-Mirroring Launcher
Strictly for iOS & iPadOS devices (Tested on iPhone 13), powered by UxPlay & GStreamer.

Author: Ezdeath26 (https://github.com/Ezdeath26)
Repository: https://github.com/Ezdeath26/smoothmirror-ios
Support (PayPal): https://paypal.me/jmaposaga22
Version: 1.0.0
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

APP_NAME = "SmoothMirror iOS"
APP_VERSION = "1.0.0"
WINDOW_TITLE = "SmoothMirror iOS // Universal AirPlay 60-FPS Engine"
REPO_URL = "https://github.com/Ezdeath26/smoothmirror-ios"
RELEASES_URL = "https://github.com/Ezdeath26/smoothmirror-ios/releases"
UXPLAY_URL = "https://github.com/FDH2/UxPlay"
UXPLAY_WINDOWS_URL = "https://github.com/leapbtw/uxplay-windows"
PAYPAL_URL = "https://paypal.me/jmaposaga22"

# HUD Dark Color Palette
C_BG = "#070B14"
C_CARD = "#0B1220"
C_BORDER = "#1B2A41"
C_CYAN = "#00E5FF"
C_CYAN_HOVER = "#00C4DB"
C_GREEN = "#00FF88"
C_AMBER = "#FFB020"
C_TEXT = "#F0F4F8"
C_MUTED = "#7F8FA6"
C_INPUT = "#060A12"
C_BTN_BG = "#0E1729"
C_BTN_HOVER = "#16243E"
C_STOP_BG = "#3D151E"
C_STOP_HOVER = "#521C28"
C_STOP_FG = "#FF453A"

PROFILES: dict[str, tuple[str, int]] = {
    "360p @ 60 FPS (Ultra-Light)": ("640x360", 60),
    "720p @ 60 FPS (Balanced Default)": ("1280x720", 60),
    "1080p @ 60 FPS (Full HD)": ("1920x1080", 60),
}
DEFAULT_PROFILE = "720p @ 60 FPS (Balanced Default)"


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

    return "Unavailable (Check 5 GHz Wi-Fi)"


def find_uxplay() -> str | None:
    """
    Locate the uxplay executable.
    On Windows: checks ./bin/uxplay.exe and ./bin/uxplay-windows.exe first,
    then falls back to shutil.which('uxplay') and shutil.which('uxplay-windows').
    On macOS: checks ./bin/uxplay then falls back to shutil.which('uxplay').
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


def _ui_font(size: int, weight: str = "normal") -> tuple[str, int, str] | tuple[str, int]:
    family = "Segoe UI" if platform.system() == "Windows" else "SF Pro Text"
    if weight == "normal":
        return (family, size)
    return (family, size, weight)


def _mono_font(size: int, weight: str = "normal") -> tuple[str, int, str] | tuple[str, int]:
    family = "Consolas" if platform.system() == "Windows" else "Menlo"
    if weight == "normal":
        return (family, size)
    return (family, size, weight)


class SmoothMirrorHUD(tk.Tk):
    """Dark Cyan HUD AirPlay 60-FPS launcher strictly for iOS & iPadOS."""

    def __init__(self) -> None:
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry("920x740")
        self.minsize(820, 660)
        self.configure(bg=C_BG)

        self.process: subprocess.Popen[str] | None = None
        self.is_running = False
        self._header_logo_img = None
        self._window_icon_img = None

        self.uxplay_path = find_uxplay()
        self.local_ip = get_local_ipv4()

        self.receiver_name_var = tk.StringVar(value=APP_NAME)
        self.ip_display_var = tk.StringVar(value=self.local_ip)
        self.profile_var = tk.StringVar(value=DEFAULT_PROFILE)
        self.obs_mode_var = tk.BooleanVar(value=False)
        self.nohold_var = tk.BooleanVar(value=True)
        self.low_latency_var = tk.BooleanVar(value=True)

        self._load_app_icon()
        self._configure_ttk_styles()
        self._build_ui()
        self._refresh_engine_status()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_app_icon(self) -> None:
        """Apply assets/smoothmirror.ico on Windows and assets/logo.png as window icon."""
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
        """Load and resize assets/logo.png to 38x38 for the top HUD header."""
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

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "HUD.TNotebook",
            background=C_BG,
            borderwidth=0,
            tabmargins=[0, 0, 0, 0],
        )
        style.configure(
            "HUD.TNotebook.Tab",
            background=C_CARD,
            foreground=C_MUTED,
            bordercolor=C_BORDER,
            lightcolor=C_BORDER,
            darkcolor=C_BORDER,
            padding=[14, 7],
            font=_ui_font(9, "bold"),
        )
        style.map(
            "HUD.TNotebook.Tab",
            background=[("selected", C_BG), ("active", C_BTN_HOVER)],
            foreground=[("selected", C_CYAN), ("active", C_TEXT)],
            bordercolor=[("selected", C_CYAN)],
        )

    def _make_hud_button(
        self,
        parent: tk.Widget,
        text: str,
        command: object,
        bg: str = C_BTN_BG,
        fg: str = C_TEXT,
        border: str = C_BORDER,
        hover_bg: str = C_BTN_HOVER,
        padx: int = 12,
        pady: int = 6,
        font: tuple = (),
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=border,
            highlightcolor=border,
            padx=padx,
            pady=pady,
            cursor="hand2",
            font=font or _ui_font(9, "bold"),
        )
        return btn

    def _build_ui(self) -> None:
        container = tk.Frame(self, bg=C_BG, padx=16, pady=12)
        container.pack(fill=tk.BOTH, expand=True)

        # --- 1. Top Header Bar ---
        header = tk.Frame(container, bg=C_BG)
        header.pack(fill=tk.X, pady=(0, 10))

        left_hdr = tk.Frame(header, bg=C_BG)
        left_hdr.pack(side=tk.LEFT, fill=tk.X, expand=True)

        logo_img = self._load_header_logo()
        if logo_img is not None:
            logo_lbl = tk.Label(left_hdr, image=logo_img, bg=C_BG, bd=0)
            logo_lbl.pack(side=tk.LEFT, padx=(0, 10))

        title_stack = tk.Frame(left_hdr, bg=C_BG)
        title_stack.pack(side=tk.LEFT)

        tk.Label(
            title_stack,
            text="SMOOTHMIRROR iOS",
            bg=C_BG,
            fg=C_CYAN,
            font=_ui_font(16, "bold"),
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            title_stack,
            text="AIRPLAY 60-FPS ENGINE // iOS & iPadOS ONLY (TESTED ON iPHONE 13)",
            bg=C_BG,
            fg=C_MUTED,
            font=_mono_font(8, "bold"),
            anchor="w",
        ).pack(anchor="w")

        right_hdr = tk.Frame(header, bg=C_BG)
        right_hdr.pack(side=tk.RIGHT, anchor="center")

        for label, cmd in (
            ("Browse", self._open_install_folder),
            ("Releases", lambda: webbrowser.open(RELEASES_URL)),
            ("OBS / TikTok Tips", self._show_tips_dialog),
            ("Buy Me a Coffee", lambda: webbrowser.open(PAYPAL_URL)),
            ("About", self._show_about_dialog),
        ):
            self._make_hud_button(
                right_hdr,
                text=label,
                command=cmd,
                padx=10,
                pady=6,
                font=_ui_font(9, "bold"),
            ).pack(side=tk.LEFT, padx=(6, 0))

        # --- 2. Status Banner Strip ---
        self.status_strip = tk.Frame(
            container,
            bg=C_CARD,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=12,
            pady=7,
        )
        self.status_strip.pack(fill=tk.X, pady=(0, 10))

        self.status_label = tk.Label(
            self.status_strip,
            text="",
            bg=C_CARD,
            fg=C_GREEN,
            font=_mono_font(9, "bold"),
            anchor="w",
        )
        self.status_label.pack(fill=tk.X)

        # --- 3. Target Panel (AIRPLAY TARGET // 5 GHZ WI-FI) ---
        target_panel = tk.Frame(
            container,
            bg=C_CARD,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=14,
            pady=10,
        )
        target_panel.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            target_panel,
            text="AIRPLAY TARGET // 5 GHZ WI-FI (iOS & iPadOS)",
            bg=C_CARD,
            fg=C_CYAN,
            font=_mono_font(9, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 8))

        target_row = tk.Frame(target_panel, bg=C_CARD)
        target_row.pack(fill=tk.X)

        # Host Wi-Fi IPv4 box
        ip_frame = tk.Frame(target_row, bg=C_CARD)
        ip_frame.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(
            ip_frame,
            text="Host Wi-Fi IPv4:",
            bg=C_CARD,
            fg=C_MUTED,
            font=_ui_font(8, "bold"),
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            ip_frame,
            textvariable=self.ip_display_var,
            bg=C_INPUT,
            fg=C_TEXT,
            font=_mono_font(10, "bold"),
            padx=10,
            pady=5,
            highlightthickness=1,
            highlightbackground=C_BORDER,
        ).pack(anchor="w", pady=(2, 0))

        # AirPlay Receiver Name input
        name_frame = tk.Frame(target_row, bg=C_CARD)
        name_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        tk.Label(
            name_frame,
            text="AirPlay Receiver Name:",
            bg=C_CARD,
            fg=C_MUTED,
            font=_ui_font(8, "bold"),
            anchor="w",
        ).pack(anchor="w")

        self.receiver_entry = tk.Entry(
            name_frame,
            textvariable=self.receiver_name_var,
            bg=C_INPUT,
            fg=C_TEXT,
            insertbackground=C_CYAN,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            highlightcolor=C_CYAN,
            font=_ui_font(10, "bold"),
        )
        self.receiver_entry.pack(fill=tk.X, ipady=4, pady=(2, 0))

        # Right-side target buttons
        btn_stack = tk.Frame(target_row, bg=C_CARD)
        btn_stack.pack(side=tk.RIGHT, anchor="s")

        self._make_hud_button(
            btn_stack,
            text="Refresh IP",
            command=self._refresh_ip,
            padx=12,
            pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))

        self._make_hud_button(
            btn_stack,
            text="Check Engine",
            command=self._check_engine_action,
            padx=12,
            pady=6,
        ).pack(side=tk.LEFT)

        tk.Label(
            target_panel,
            text="Connect iPhone/iPad & PC to the same 5 GHz Wi-Fi, then Control Center -> Screen Mirroring.",
            bg=C_CARD,
            fg=C_AMBER,
            font=_ui_font(9),
            anchor="w",
        ).pack(fill=tk.X, pady=(8, 0))

        # --- 4. Main Tabbed Panel (ttk.Notebook) ---
        self.notebook = ttk.Notebook(container, style="HUD.TNotebook")
        self.notebook.pack(fill=tk.X, pady=(0, 12))

        tab_mirror = tk.Frame(
            self.notebook,
            bg=C_BG,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=14,
            pady=12,
        )
        tab_checklist = tk.Frame(
            self.notebook,
            bg=C_BG,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=14,
            pady=12,
        )

        self.notebook.add(tab_mirror, text="MIRROR & ENGINE")
        self.notebook.add(tab_checklist, text="WI-FI & iOS CHECKLIST")

        self._build_mirror_tab(tab_mirror)
        self._build_checklist_tab(tab_checklist)

        # --- 5. Bottom Section (TELEMETRY CONSOLE & DIAGNOSTICS) ---
        console_card = tk.Frame(
            container,
            bg=C_CARD,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=12,
            pady=10,
        )
        console_card.pack(fill=tk.BOTH, expand=True)

        console_hdr = tk.Frame(console_card, bg=C_CARD)
        console_hdr.pack(fill=tk.X, pady=(0, 6))

        tk.Label(
            console_hdr,
            text="TELEMETRY CONSOLE & DIAGNOSTICS",
            bg=C_CARD,
            fg=C_CYAN,
            font=_mono_font(9, "bold"),
            anchor="w",
        ).pack(side=tk.LEFT)

        self._make_hud_button(
            console_hdr,
            text="Clear Logs",
            command=self._clear_logs,
            padx=8,
            pady=2,
            font=_ui_font(8, "bold"),
        ).pack(side=tk.RIGHT)

        self.log_text = scrolledtext.ScrolledText(
            console_card,
            height=7,
            bg=C_INPUT,
            fg=C_TEXT,
            insertbackground=C_CYAN,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=_mono_font(9),
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _build_mirror_tab(self, parent: tk.Frame) -> None:
        # RESOLUTION & 60 FPS PROFILE
        res_card = tk.Frame(
            parent,
            bg=C_CARD,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=12,
            pady=10,
        )
        res_card.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            res_card,
            text="RESOLUTION & 60 FPS PROFILE",
            bg=C_CARD,
            fg=C_CYAN,
            font=_mono_font(9, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        radio_row = tk.Frame(res_card, bg=C_CARD)
        radio_row.pack(fill=tk.X)

        for label in PROFILES:
            rb = tk.Radiobutton(
                radio_row,
                text=label,
                variable=self.profile_var,
                value=label,
                bg=C_CARD,
                fg=C_TEXT,
                selectcolor=C_INPUT,
                activebackground=C_CARD,
                activeforeground=C_CYAN,
                highlightthickness=0,
                cursor="hand2",
                font=_ui_font(9, "bold"),
            )
            rb.pack(side=tk.LEFT, padx=(0, 22))

        # DISPLAY & STREAM OPTIONS
        opt_card = tk.Frame(
            parent,
            bg=C_CARD,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=12,
            pady=10,
        )
        opt_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            opt_card,
            text="DISPLAY & STREAM OPTIONS",
            bg=C_CARD,
            fg=C_CYAN,
            font=_mono_font(9, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        opt_row = tk.Frame(opt_card, bg=C_CARD)
        opt_row.pack(fill=tk.X)

        for text, var in (
            ("OBS / TikTok Live Clean Mode (-fs fullscreen/borderless)", self.obs_mode_var),
            ("Allow Multiple / Auto-Reset (-nohold)", self.nohold_var),
            ("Force Low-Latency Sync", self.low_latency_var),
        ):
            cb = tk.Checkbutton(
                opt_row,
                text=text,
                variable=var,
                bg=C_CARD,
                fg=C_TEXT,
                selectcolor=C_INPUT,
                activebackground=C_CARD,
                activeforeground=C_CYAN,
                highlightthickness=0,
                cursor="hand2",
                font=_ui_font(9),
            )
            cb.pack(side=tk.LEFT, padx=(0, 18))

        # Action Button Row
        action_row = tk.Frame(parent, bg=C_BG)
        action_row.pack(fill=tk.X)

        self.start_btn = tk.Button(
            action_row,
            text="▶ START MIRRORING",
            command=self.start_mirroring,
            bg=C_CYAN,
            fg="#041018",
            activebackground=C_CYAN_HOVER,
            activeforeground="#041018",
            disabledforeground="#1B4F5C",
            relief=tk.FLAT,
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            font=_ui_font(10, "bold"),
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.stop_btn = tk.Button(
            action_row,
            text="■ STOP",
            command=self.stop_mirroring,
            bg=C_STOP_BG,
            fg=C_STOP_FG,
            activebackground=C_STOP_HOVER,
            activeforeground=C_STOP_FG,
            disabledforeground="#7D353C",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=C_STOP_FG,
            highlightcolor=C_STOP_FG,
            padx=18,
            pady=8,
            cursor="hand2",
            state=tk.DISABLED,
            font=_ui_font(10, "bold"),
        )
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))

        self._make_hud_button(
            action_row,
            text="Copy Exact Command",
            command=self._copy_exact_command,
            padx=14,
            pady=8,
            font=_ui_font(9, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 10))

        self._make_hud_button(
            action_row,
            text="Export .BAT Presets",
            command=self._export_bat_presets,
            padx=14,
            pady=8,
            font=_ui_font(9, "bold"),
        ).pack(side=tk.LEFT)

    def _build_checklist_tab(self, parent: tk.Frame) -> None:
        checklist_card = tk.Frame(
            parent,
            bg=C_CARD,
            highlightthickness=1,
            highlightbackground=C_BORDER,
            padx=14,
            pady=12,
        )
        checklist_card.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            checklist_card,
            text="WI-FI & iOS AIRPLAY CHECKLIST (TESTED ON iPHONE 13)",
            bg=C_CARD,
            fg=C_CYAN,
            font=_mono_font(9, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 8))

        items = [
            "1. 5 GHz Wi-Fi Band: Connect both your iPhone/iPad and PC/Mac to the same 5 GHz Wi-Fi network (avoid 2.4 GHz congestion; Ethernet on PC is ideal).",
            "2. Disable iOS Low Power Mode: Open Settings -> Battery -> turn OFF Low Power Mode so iOS does not throttle AirPlay 60 FPS encoding.",
            "3. Apple Bonjour Active (Windows): Ensure Apple Bonjour / mDNSResponder is installed and running so your iPhone/iPad discovers the AirPlay receiver.",
            "4. Windows Firewall & Port 5353 (mDNS): Allow uxplay / SmoothMirror iOS through Windows Defender Firewall (Private Network) and UDP port 5353.",
            "5. Control Center Mirroring: Swipe down from top-right on your iPhone/iPad -> tap Screen Mirroring -> select 'SmoothMirror iOS'.",
            "6. OBS Studio / TikTok Live Capture: Add a Window Capture source targeting the UxPlay / SmoothMirror iOS window, and never minimize it during stream.",
        ]
        for line in items:
            tk.Label(
                checklist_card,
                text=line,
                bg=C_CARD,
                fg=C_TEXT,
                font=_ui_font(9),
                anchor="w",
                justify=tk.LEFT,
                wraplength=820,
            ).pack(fill=tk.X, pady=3)

    # --- Actions & Helpers ---

    def _build_command(self) -> list[str] | None:
        uxplay_path = find_uxplay()
        if not uxplay_path:
            return None

        receiver_name = self.receiver_name_var.get().strip() or APP_NAME
        res, fps = PROFILES.get(self.profile_var.get(), PROFILES[DEFAULT_PROFILE])

        cmd = [uxplay_path, "-n", receiver_name, "-s", res, "-fps", str(fps)]
        if self.obs_mode_var.get():
            cmd.append("-fs")
        if self.nohold_var.get():
            cmd.append("-nohold")
        if self.low_latency_var.get():
            cmd.extend(["-vsync", "no"])
        return cmd

    def _refresh_engine_status(self) -> None:
        self.uxplay_path = find_uxplay()
        if self.uxplay_path:
            self.status_label.configure(
                text=f"ONLINE // UxPlay AirPlay Engine  |  BIN: {self.uxplay_path}",
                fg=C_GREEN,
            )
        else:
            self.status_label.configure(
                text="OFFLINE // UxPlay AirPlay binary not found — place uxplay.exe / uxplay-windows.exe in bin/ or install UxPlay",
                fg=C_AMBER,
            )

    def _refresh_ip(self) -> None:
        self.local_ip = get_local_ipv4()
        self.ip_display_var.set(self.local_ip)
        self._append_log(f"[HUD] Host Wi-Fi IPv4 refreshed: {self.local_ip}")

    def _check_engine_action(self) -> None:
        self._refresh_engine_status()
        if self.uxplay_path:
            self._append_log(f"[HUD] Engine verified: {self.uxplay_path}")
            messagebox.showinfo(
                "Engine Ready",
                f"UxPlay AirPlay Engine detected:\n\n{self.uxplay_path}\n\nHost OS: {get_os_label()}\nHost IPv4: {self.local_ip}",
                parent=self,
            )
        else:
            self._append_log("[HUD] Engine check failed: uxplay binary missing.")
            messagebox.showwarning(
                "UxPlay Binary Missing",
                "Could not locate uxplay.exe / uxplay-windows.exe (Windows) or uxplay (macOS).\n\nPlace it in ./bin/ or install UxPlay + GStreamer on PATH.",
                parent=self,
            )

    def _open_install_folder(self) -> None:
        target = get_base_dir()
        try:
            if platform.system() == "Windows":
                os.startfile(str(target))
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", str(target)])
            else:
                subprocess.Popen(["xdg-open", str(target)])
        except Exception as exc:
            self._append_log(f"[HUD] Could not open folder: {exc}")

    def _copy_exact_command(self) -> None:
        cmd = self._build_command()
        if cmd is None:
            messagebox.showerror(
                "UxPlay Not Found",
                "Cannot build command because the UxPlay binary was not found in bin/ or PATH.",
                parent=self,
            )
            return
        cmd_str = subprocess.list2cmdline(cmd) if platform.system() == "Windows" else " ".join(cmd)
        self.clipboard_clear()
        self.clipboard_append(cmd_str)
        self._append_log(f"[HUD] Copied command to clipboard: {cmd_str}")

    def _export_bat_presets(self) -> None:
        save_path = filedialog.asksaveasfilename(
            parent=self,
            title="Export SmoothMirror iOS .BAT Presets",
            defaultextension=".bat",
            initialfile="smoothmirror_ios_presets.bat",
            filetypes=[("Windows Batch Script", "*.bat"), ("All Files", "*.*")],
        )
        if not save_path:
            return

        uxplay_ref = self.uxplay_path or r"%~dp0bin\uxplay-windows.exe"
        receiver_name = self.receiver_name_var.get().strip() or APP_NAME
        extra_flags = []
        if self.obs_mode_var.get():
            extra_flags.append("-fs")
        if self.nohold_var.get():
            extra_flags.append("-nohold")
        if self.low_latency_var.get():
            extra_flags.append("-vsync no")
        flags_str = (" " + " ".join(extra_flags)) if extra_flags else ""

        content = (
            "@echo off\n"
            "title SmoothMirror iOS - Exported 60 FPS Presets\n"
            f'set "UXPLAY={uxplay_ref}"\n'
            ":menu\n"
            "cls\n"
            "echo SmoothMirror iOS // AirPlay 60-FPS Presets (Tested on iPhone 13)\n"
            "echo [1] 360p  @ 60 FPS (640x360)\n"
            "echo [2] 720p  @ 60 FPS (1280x720)\n"
            "echo [3] 1080p @ 60 FPS (1920x1080)\n"
            "echo [4] Exit\n"
            'set /p "c=Choose (1-4): "\n'
            'if "%c%"=="1" "%UXPLAY%" -n "' + receiver_name + '" -s 640x360 -fps 60' + flags_str + "\n"
            'if "%c%"=="2" "%UXPLAY%" -n "' + receiver_name + '" -s 1280x720 -fps 60' + flags_str + "\n"
            'if "%c%"=="3" "%UXPLAY%" -n "' + receiver_name + '" -s 1920x1080 -fps 60' + flags_str + "\n"
            'if "%c%"=="4" exit /b 0\n'
            "pause\n"
            "goto menu\n"
        )
        try:
            Path(save_path).write_text(content, encoding="utf-8")
            self._append_log(f"[HUD] Exported .BAT presets to: {save_path}")
            messagebox.showinfo("Export Complete", f"Saved .BAT presets to:\n{save_path}", parent=self)
        except OSError as exc:
            messagebox.showerror("Export Failed", f"Could not write file:\n{exc}", parent=self)

    def _clear_logs(self) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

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
            self.receiver_entry.configure(state=tk.DISABLED)
        else:
            self.start_btn.configure(state=tk.NORMAL)
            self.stop_btn.configure(state=tk.DISABLED)
            self.receiver_entry.configure(state=tk.NORMAL)

    def start_mirroring(self) -> None:
        if self.is_running:
            return

        cmd = self._build_command()
        if cmd is None:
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
                    "2. Or install UxPlay + GStreamer and ensure 'uxplay' is on your PATH."
                ),
                parent=self,
            )
            return

        self._append_log(f"[ENGINE] Launching: {' '.join(cmd)}")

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
            self._append_log(f"[ENGINE] Failed to start UxPlay: {exc}")
            messagebox.showerror("Launch Error", f"Failed to start UxPlay:\n{exc}", parent=self)
            self.process = None
            return

        self._set_running_state(True)
        threading.Thread(
            target=self._stream_process_output,
            args=(self.process,),
            daemon=True,
        ).start()

    def _stream_process_output(self, proc: subprocess.Popen[str]) -> None:
        try:
            if proc.stdout is not None:
                for line in proc.stdout:
                    self.after(0, self._append_log, line)
        except Exception as exc:
            self.after(0, self._append_log, f"[ENGINE] Log stream error: {exc}")
        finally:
            return_code = proc.wait()
            self.after(0, self._on_process_exit, proc, return_code)

    def _on_process_exit(self, proc: subprocess.Popen[str], return_code: int) -> None:
        if self.process is proc:
            self.process = None
            self._set_running_state(False)
            self._append_log(f"[ENGINE] Receiver stopped (exit code {return_code}).")

    def stop_mirroring(self) -> None:
        proc = self.process
        if proc is None:
            self._set_running_state(False)
            return

        self._append_log("[ENGINE] Stopping AirPlay receiver...")
        try:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=2)
        except OSError as exc:
            self._append_log(f"[ENGINE] Error stopping process: {exc}")
        finally:
            self.process = None
            self._set_running_state(False)

    # --- Modal Dialogs ---

    def _create_modal(self, title: str, width: int, height: int) -> tk.Toplevel:
        dlg = tk.Toplevel(self)
        dlg.title(title)
        dlg.configure(bg=C_BG)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()

        if self._window_icon_img is not None:
            try:
                dlg.iconphoto(False, self._window_icon_img)
            except Exception:
                pass

        self.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - width) // 2
        y = self.winfo_y() + (self.winfo_height() - height) // 2
        dlg.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")
        return dlg

    def _show_tips_dialog(self) -> None:
        dlg = self._create_modal(
            "TikTok Live & OBS Studio — Best Performance Tips", 650, 440
        )
        body = tk.Frame(dlg, bg=C_BG, padx=22, pady=18)
        body.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            body,
            text="TIKTOK LIVE & OBS STUDIO // BEST PERFORMANCE TIPS",
            bg=C_BG,
            fg=C_CYAN,
            font=_ui_font(12, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 14))

        sections = [
            (
                "1. CAPTURE SOURCE IN OBS / TIKTOK LIVE STUDIO",
                [
                    "- Add a 'Window Capture' source and select the SmoothMirror iOS / UxPlay window.",
                    "- Keep the mirrored window on screen (do not minimize it, or Windows pauses rendering).",
                ],
            ),
            (
                "2. 60 FPS CAP & RESOLUTION (1080p vs 720p)",
                [
                    "- TikTok Live and OBS cap output at 60 FPS, matching SmoothMirror iOS cleanly.",
                    "- 1080p @ 60 FPS gives the sharpest image on strong 5 GHz Wi-Fi (tested on iPhone 13).",
                    "- Switch to 720p @ 60 FPS if you notice micro-stutters on congested networks.",
                ],
            ),
            (
                "3. ZERO-STUTTER AIRPLAY SETTINGS",
                [
                    "- Keep both your iPhone/iPad and PC on the same 5 GHz Wi-Fi network.",
                    "- Turn OFF iOS Low Power Mode (Settings -> Battery) to prevent frame-rate throttling.",
                    "- Keep your PC connected via Ethernet to your router if available.",
                ],
            ),
        ]

        for heading, bullets in sections:
            tk.Label(
                body,
                text=heading,
                bg=C_BG,
                fg=C_TEXT,
                font=_mono_font(9, "bold"),
                anchor="w",
            ).pack(fill=tk.X, pady=(4, 2))
            for b in bullets:
                tk.Label(
                    body,
                    text=f"  {b}",
                    bg=C_BG,
                    fg=C_MUTED,
                    font=_ui_font(9),
                    anchor="w",
                    justify=tk.LEFT,
                    wraplength=595,
                ).pack(fill=tk.X, pady=1)

        btn_row = tk.Frame(body, bg=C_BG)
        btn_row.pack(fill=tk.X, side=tk.BOTTOM, pady=(14, 0))

        tk.Button(
            btn_row,
            text="Close",
            command=dlg.destroy,
            bg=C_CYAN,
            fg="#041018",
            activebackground=C_CYAN_HOVER,
            activeforeground="#041018",
            relief=tk.FLAT,
            bd=0,
            padx=24,
            pady=7,
            cursor="hand2",
            font=_ui_font(9, "bold"),
        ).pack(side=tk.RIGHT)

    def _show_about_dialog(self) -> None:
        dlg = self._create_modal("About SmoothMirror iOS", 640, 380)
        body = tk.Frame(dlg, bg=C_BG, padx=22, pady=18)
        body.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            body,
            text="SMOOTHMIRROR iOS",
            bg=C_BG,
            fg=C_CYAN,
            font=_ui_font(15, "bold"),
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            body,
            text="Universal Zero-Overhead AirPlay iOS & iPadOS Screen Mirroring Launcher",
            bg=C_BG,
            fg=C_MUTED,
            font=_ui_font(9),
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 14))

        credits_lines = [
            "Author / Publisher: Ezdeath26",
            f"Repository: {REPO_URL}",
            f"Support (PayPal): {PAYPAL_URL}",
            "Compatibility: iOS & iPadOS AirPlay Devices Only (Tested on iPhone 13)",
            "",
            "Powered by UxPlay & GStreamer:",
            f"Special thanks to FDH2 ({UXPLAY_URL}),",
            f"leapbtw/uxplay-windows ({UXPLAY_WINDOWS_URL}),",
            "and the GStreamer project for AirPlay mirroring and video decoding.",
        ]

        for line in credits_lines:
            tk.Label(
                body,
                text=line,
                bg=C_BG,
                fg=C_TEXT if line else C_MUTED,
                font=_ui_font(9),
                anchor="w",
                justify=tk.LEFT,
                wraplength=590,
            ).pack(fill=tk.X, pady=1)

        btn_row = tk.Frame(body, bg=C_BG)
        btn_row.pack(fill=tk.X, side=tk.BOTTOM, pady=(16, 0))

        tk.Button(
            btn_row,
            text="Buy Me a Coffee (PayPal)",
            command=lambda: webbrowser.open(PAYPAL_URL),
            bg=C_CYAN,
            fg="#041018",
            activebackground=C_CYAN_HOVER,
            activeforeground="#041018",
            relief=tk.FLAT,
            bd=0,
            padx=14,
            pady=7,
            cursor="hand2",
            font=_ui_font(9, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        self._make_hud_button(
            btn_row,
            text="SmoothMirror iOS GitHub",
            command=lambda: webbrowser.open(REPO_URL),
            padx=12,
            pady=7,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self._make_hud_button(
            btn_row,
            text="UxPlay GitHub",
            command=lambda: webbrowser.open(UXPLAY_URL),
            padx=12,
            pady=7,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self._make_hud_button(
            btn_row,
            text="Close",
            command=dlg.destroy,
            padx=14,
            pady=7,
        ).pack(side=tk.RIGHT)

    def _on_close(self) -> None:
        self.stop_mirroring()
        self.destroy()


def main() -> None:
    app = SmoothMirrorHUD()
    app.mainloop()


if __name__ == "__main__":
    main()
