![SmoothMirror iOS Thumbnail](assets/thumbnail.png)

# SmoothMirror iOS

Version 1.0.0
Author: https://github.com/Ezdeath26

SmoothMirror iOS is a lightweight, cross-platform AirPlay screen-mirroring launcher built strictly for iOS and iPadOS devices, powered by UxPlay and GStreamer.

## Features

- Resolution and frame rate presets: 360p (640x360), 720p (1280x720), and 1080p (1920x1080) at 60 FPS
- Pure Black Dark Mode (#000000) default theme with instant Light Mode (#F5F5F7) toggle
- OBS and TikTok Live clean mode (-fs fullscreen/borderless output)
- Universal iPhone and iPad AirPlay support (all AirPlay-compatible iOS and iPadOS devices)
- Auto-detected host OS and local Wi-Fi IPv4 connection banner
- Collapsible live UxPlay / GStreamer log panel with clean subprocess shutdown

## Setup Instructions (Windows)

1. Ensure your iPhone or iPad and PC are on the same 5 GHz Wi-Fi network.
2. Disable Low Power Mode on iOS (Settings -> Battery -> Low Power Mode) for smooth 60 FPS frame pacing.
3. Install Apple Bonjour if not already installed (required for AirPlay discovery on Windows).
4. Run the Windows installer from the installer folder (or run `python smoothmirror_ios.py`).
5. Click Start Mirroring, then on your iPhone/iPad open Control Center -> Screen Mirroring -> SmoothMirror iOS.

## Setup Instructions (macOS)

1. Install UxPlay via Homebrew (`brew install uxplay`) or place the compiled `uxplay` binary in `bin/`.
2. Open `installer/SmoothMirrorIOS.dmg` and drag SmoothMirror iOS to Applications.
3. Connect both devices to the same 5 GHz Wi-Fi and mirror from Control Center.

## Building Installers Locally

Install packaging dependencies first:

```bash
pip install -r requirements.txt
```

Windows (.msi installer via cx_Freeze, output to `installer/`):

```powershell
python build_msi.py bdist_msi
```

macOS (.dmg image via PyInstaller and hdiutil, output to `installer/SmoothMirrorIOS.dmg`):

```bash
chmod +x build_macos_dmg.sh
./build_macos_dmg.sh
```

## GitHub Actions CI

The workflow in `.github/workflows/build.yml` automatically builds and uploads release artifacts on push, pull request, or manual dispatch:

- `build-windows` (windows-latest): Builds the Windows installer and uploads `installer/*.msi`.
- `build-macos` (macos-latest): Runs `./build_macos_dmg.sh` and uploads `installer/SmoothMirrorIOS.dmg`.

## Open-Source Credits

- UxPlay: https://github.com/FDH2/UxPlay
- uxplay-windows: https://github.com/leapbtw/uxplay-windows
- GStreamer: https://gstreamer.freedesktop.org/
