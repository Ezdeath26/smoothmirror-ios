![SmoothMirror iOS Thumbnail](assets/thumbnail.png)

# SmoothMirror iOS

Version 1.0.0
Author: Ezdeath26
Repository: https://github.com/Ezdeath26/smoothmirror-ios
Compatibility: iOS and iPadOS devices only (Tested on iPhone 13)

SmoothMirror iOS is a lightweight, dark cyan HUD AirPlay 60-FPS screen-mirroring launcher built strictly for iOS and iPadOS devices, powered by UxPlay and GStreamer.

## Features

- Resolution and frame rate profiles: 360p (640x360), 720p (1280x720), and 1080p (1920x1080) at 60 FPS
- Dark Cyan HUD interface (#070B14) with live engine status strip, Wi-Fi IPv4 target panel, and telemetry console
- OBS Studio and TikTok Live clean mode (-fs fullscreen/borderless output)
- Allow Multiple / Auto-Reset (-nohold) and Force Low-Latency Sync (-vsync no) options
- Built-in OBS / TikTok Tips dialog, About dialog, Copy Exact Command, and Export .BAT Presets
- Dedicated Wi-Fi & iOS AirPlay checklist tab

## Setup Instructions (Windows)

1. Connect your iPhone or iPad and your Windows PC to the same 5 GHz Wi-Fi network (Ethernet on the PC is ideal).
2. Disable Low Power Mode on iOS (Settings -> Battery -> Low Power Mode) for smooth 60 FPS frame pacing.
3. Ensure Apple Bonjour is installed and active on Windows (required for AirPlay discovery), and allow SmoothMirror iOS / UxPlay through Windows Defender Firewall.
4. Run the Windows installer from the installer folder (`installer/SmoothMirror iOS-1.0.0-win64.msi`) or run `python smoothmirror_ios.py` from source.
5. Click START MIRRORING, then on your iPhone/iPad open Control Center -> Screen Mirroring -> SmoothMirror iOS.

## Setup Instructions (macOS)

1. Install UxPlay via Homebrew (`brew install uxplay`) or place the compiled `uxplay` binary in `bin/`.
2. Open `installer/SmoothMirrorIOS.dmg` and drag SmoothMirror iOS to Applications.
3. Connect both your iPhone/iPad and Mac to the same 5 GHz Wi-Fi network and mirror from Control Center -> Screen Mirroring -> SmoothMirror iOS.

## Building Installers Locally

Install packaging dependencies first:

```bash
pip install -r requirements.txt
```

Windows (.msi installer and uninstaller output to `installer/`):

```powershell
python build_msi.py bdist_msi
```

macOS (.dmg image output to `installer/SmoothMirrorIOS.dmg`):

```bash
chmod +x build_macos_dmg.sh
./build_macos_dmg.sh
```

## Uninstalling on Windows

You can uninstall SmoothMirror iOS in either of two ways:

1. Open Windows Settings -> Apps -> Installed apps -> SmoothMirror iOS -> Uninstall.
2. Run the dedicated 1-click uninstaller script `installer/uninstall_smoothmirror_ios.bat` (or use the Uninstall SmoothMirror iOS Start Menu shortcut).

## Support / Buy Me a Coffee

If SmoothMirror iOS helps your iPhone/iPad streams or recordings, you can support ongoing development:

- PayPal (@jmaposaga22): https://paypal.me/jmaposaga22
- GitHub Repository: https://github.com/Ezdeath26/smoothmirror-ios

## Open-Source Credits

- UxPlay: https://github.com/FDH2/UxPlay
- uxplay-windows: https://github.com/leapbtw/uxplay-windows
- GStreamer: https://gstreamer.freedesktop.org/
