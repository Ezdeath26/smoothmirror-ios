#!/usr/bin/env bash
set -euo pipefail

APP_NAME="SmoothMirror iOS"
SCRIPT_NAME="smoothmirror_ios.py"
INSTALLER_DIR="installer"
DMG_PATH="${INSTALLER_DIR}/SmoothMirrorIOS.dmg"
STAGING_DIR="dist/dmg_staging"
ICON_ICNS="assets/smoothmirror.icns"
LOGO_PNG="assets/logo.png"

echo "=== Building ${APP_NAME} for macOS ==="

rm -rf build dist "${DMG_PATH}"
mkdir -p "${INSTALLER_DIR}"

# Generate .icns from assets/logo.png on macOS if .icns does not exist
if [ ! -f "${ICON_ICNS}" ] && [ -f "${LOGO_PNG}" ]; then
    echo "=== Converting ${LOGO_PNG} to ${ICON_ICNS} ==="
    ICONSET_DIR="build/smoothmirror.iconset"
    mkdir -p "${ICONSET_DIR}"
    sips -z 16 16     "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_16x16.png" >/dev/null
    sips -z 32 32     "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_16x16@2x.png" >/dev/null
    sips -z 32 32     "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_32x32.png" >/dev/null
    sips -z 64 64     "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_32x32@2x.png" >/dev/null
    sips -z 128 128   "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_128x128.png" >/dev/null
    sips -z 256 256   "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_128x128@2x.png" >/dev/null
    sips -z 256 256   "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_256x256.png" >/dev/null
    sips -z 512 512   "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_256x256@2x.png" >/dev/null
    sips -z 512 512   "${LOGO_PNG}" --out "${ICONSET_DIR}/icon_512x512.png" >/dev/null
    iconutil -c icns "${ICONSET_DIR}" -o "${ICON_ICNS}"
fi

PYINSTALLER_ARGS=(
    --noconfirm
    --clean
    --windowed
    --name "${APP_NAME}"
)

if [ -f "${ICON_ICNS}" ]; then
    PYINSTALLER_ARGS+=(--icon "${ICON_ICNS}")
fi

if [ -d "bin" ]; then
    PYINSTALLER_ARGS+=(--add-data "bin:bin")
fi

if [ -d "assets" ]; then
    PYINSTALLER_ARGS+=(--add-data "assets:assets")
fi

python3 -m PyInstaller "${PYINSTALLER_ARGS[@]}" "${SCRIPT_NAME}"

APP_BUNDLE="dist/${APP_NAME}.app"
if [ ! -d "${APP_BUNDLE}" ]; then
    echo "Error: Expected app bundle not found at ${APP_BUNDLE}" >&2
    exit 1
fi

echo "=== Packaging ${DMG_PATH} ==="
mkdir -p "${STAGING_DIR}"
cp -R "${APP_BUNDLE}" "${STAGING_DIR}/"
ln -s /Applications "${STAGING_DIR}/Applications"

hdiutil create \
    -volname "${APP_NAME}" \
    -srcfolder "${STAGING_DIR}" \
    -ov \
    -format UDZO \
    "${DMG_PATH}"

rm -rf "${STAGING_DIR}"
echo "=== Successfully created ${DMG_PATH} ==="
