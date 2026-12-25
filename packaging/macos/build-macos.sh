#!/bin/sh
# Builds the macOS installer (a .dmg with the app inside). Run it on a Mac:
#
#   ./packaging/macos/build-macos.sh [arm64|x86_64]      (default: the architecture of this Mac)
#   -> dist/Kdenlive-Auto-Blur-Tool-<version>-macos-<arch>.dmg
#
# arm64 = Apple silicon (M1 and newer), x86_64 = Intel Macs. The app is the Python script together with its own
# copy of Python 3.12 (python-build-standalone, includes Tcl/Tk), so nothing has to be installed first. On the
# first start the app downloads PyTorch, Ultralytics, OpenCV... into ~/Library/Application Support/kdenlive-blur-gui.
#
# Signing (optional; without it the app is only ad-hoc signed and macOS asks the user to confirm the first start):
#   MACOS_SIGN_IDENTITY="Developer ID Application: Your Name (TEAMID)"   sign with your Developer ID certificate
#   APPLE_ID=... APPLE_TEAM_ID=... APPLE_APP_PASSWORD=...                also notarize and staple the .dmg
#   BUNDLE_ID=...                                                        bundle identifier (default below)
set -eu

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' kdenlive_blur_gui.py)"
[ -n "$VERSION" ] || { echo "Could not read the app version from kdenlive_blur_gui.py" >&2; exit 1; }

# The Python that is packaged into the app. Tcl/Tk 8.6 builds, pinned together with their checksums.
# (To update: pick a release from https://github.com/astral-sh/python-build-standalone/releases, take the
#  cpython-3.12.x "install_only" files for aarch64 and x86_64 apple-darwin and the sums from SHA256SUMS.)
PBS_TAG="20250902"
PY_VERSION="3.12.11"
SHA_AARCH64="9eb6cd7e9ad083cb6eec77bb6e3e9d3426042ed9bcf880c3e1704b1797c1c315"
SHA_X86_64="7d3ac8ae0f6a1d839ed77ac45cec2b30f847d3da389ae66e7a1d240bd548b499"

case "${1:-$(uname -m)}" in
    arm64|aarch64)  ARCH="arm64";  PBS_ARCH="aarch64"; PBS_SHA="$SHA_AARCH64"; MIN_MACOS="11.0" ;;
    x86_64|x64|intel) ARCH="x86_64"; PBS_ARCH="x86_64";  PBS_SHA="$SHA_X86_64";  MIN_MACOS="10.15" ;;
    *) echo "Unknown architecture '$1' (use arm64 or x86_64)" >&2; exit 1 ;;
esac

APP_NAME="Kdenlive Auto-Blur Tool"
BUNDLE_ID="${BUNDLE_ID:-io.github.kdenlive-blur-gui.autoblur}"
OUT="build/macos/$ARCH"
APP="$OUT/$APP_NAME.app"
DMG="dist/Kdenlive-Auto-Blur-Tool-$VERSION-macos-$ARCH.dmg"
FILE="cpython-$PY_VERSION+$PBS_TAG-$PBS_ARCH-apple-darwin-install_only.tar.gz"
URL="https://github.com/astral-sh/python-build-standalone/releases/download/$PBS_TAG/cpython-$PY_VERSION%2B$PBS_TAG-$PBS_ARCH-apple-darwin-install_only.tar.gz"
CACHE="build/macos/cache"

echo "==> Kdenlive Auto-Blur Tool $VERSION for macOS ($ARCH)"

# --- 1. Python ---------------------------------------------------------------------------------------------
mkdir -p "$CACHE" dist
if [ ! -f "$CACHE/$FILE" ]; then
    echo "==> Downloading Python $PY_VERSION ($PBS_ARCH)"
    curl -fL --retry 3 -o "$CACHE/$FILE.part" "$URL"
    mv "$CACHE/$FILE.part" "$CACHE/$FILE"
fi
echo "$PBS_SHA  $CACHE/$FILE" | shasum -a 256 -c -

# --- 2. App bundle -----------------------------------------------------------------------------------------
rm -rf "$OUT"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
tar xzf "$CACHE/$FILE" -C "$APP/Contents/Resources"                      # -> Resources/python
rm -rf "$APP/Contents/Resources/python/lib/python3.12/test" "$APP/Contents/Resources/python/lib/python3.12/turtledemo"
install -m 644 kdenlive_blur_gui.py "$APP/Contents/Resources/kdenlive_blur_gui.py"
install -m 644 kdenlive-blur-gui.png "$APP/Contents/Resources/kdenlive-blur-gui.png"      # window / Dock icon
install -m 644 LICENSE "$APP/Contents/Resources/LICENSE"
install -m 644 README.md "$APP/Contents/Resources/README.md"

# Icon (.icns) from the PNG files of the repository
ICONSET="$OUT/autoblur-gui.iconset"
mkdir -p "$ICONSET"
cp assets/icons/16.png   "$ICONSET/icon_16x16.png"
cp assets/icons/32.png   "$ICONSET/icon_16x16@2x.png"
cp assets/icons/32.png   "$ICONSET/icon_32x32.png"
cp assets/icons/64.png   "$ICONSET/icon_32x32@2x.png"
cp assets/icons/128.png  "$ICONSET/icon_128x128.png"
cp assets/icons/256.png  "$ICONSET/icon_128x128@2x.png"
cp assets/icons/256.png  "$ICONSET/icon_256x256.png"
cp assets/icons/512.png  "$ICONSET/icon_256x256@2x.png"
cp assets/icons/512.png  "$ICONSET/icon_512x512.png"
cp assets/kdenlive-blur-gui-1024.png "$ICONSET/icon_512x512@2x.png"
iconutil -c icns -o "$APP/Contents/Resources/autoblur-gui.icns" "$ICONSET"
rm -rf "$ICONSET"

# Launcher: starts the packaged Python with the script
cat > "$APP/Contents/MacOS/kdenlive-blur-gui" <<'LAUNCHER'
#!/bin/sh
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# Apps started from the Finder get a minimal PATH: add the usual places of ffmpeg (Homebrew, MacPorts).
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:/opt/local/bin"
export PYTHONNOUSERSITE=1
exec "$HERE/Resources/python/bin/python3" "$HERE/Resources/kdenlive_blur_gui.py" "$@"
LAUNCHER
chmod 755 "$APP/Contents/MacOS/kdenlive-blur-gui"

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>                  <string>$APP_NAME</string>
    <key>CFBundleDisplayName</key>           <string>$APP_NAME</string>
    <key>CFBundleIdentifier</key>            <string>$BUNDLE_ID</string>
    <key>CFBundleExecutable</key>            <string>kdenlive-blur-gui</string>
    <key>CFBundleIconFile</key>              <string>autoblur-gui</string>
    <key>CFBundlePackageType</key>           <string>APPL</string>
    <key>CFBundleInfoDictionaryVersion</key> <string>6.0</string>
    <key>CFBundleShortVersionString</key>    <string>$VERSION</string>
    <key>CFBundleVersion</key>               <string>$VERSION</string>
    <key>LSMinimumSystemVersion</key>        <string>$MIN_MACOS</string>
    <key>LSApplicationCategoryType</key>     <string>public.app-category.video</string>
    <key>NSHighResolutionCapable</key>       <true/>
    <key>NSHumanReadableCopyright</key>      <string>Copyright 2026 Dietmar Schnabel. AGPL-3.0-or-later.</string>
    <key>NSDocumentsFolderUsageDescription</key>      <string>The tool reads your Kdenlive projects and videos and writes the result next to them.</string>
    <key>NSDesktopFolderUsageDescription</key>        <string>The tool reads your Kdenlive projects and videos and writes the result next to them.</string>
    <key>NSDownloadsFolderUsageDescription</key>      <string>The tool reads your Kdenlive projects and videos and writes the result next to them.</string>
    <key>NSRemovableVolumesUsageDescription</key>     <string>The tool reads your Kdenlive projects and videos and writes the result next to them.</string>
</dict>
</plist>
PLIST

# --- 3. Signing --------------------------------------------------------------------------------------------
IDENTITY="${MACOS_SIGN_IDENTITY:--}"
if [ "$IDENTITY" = "-" ]; then
    echo "==> Ad-hoc signing (no Developer ID certificate given)"
    codesign --force --deep --sign - "$APP"
else
    echo "==> Signing with: $IDENTITY"
    ENT="packaging/macos/entitlements.plist"
    # every Mach-O file first (libraries, Python), then the bundle itself
    find "$APP/Contents" -type f | while IFS= read -r f; do
        if file "$f" | grep -q "Mach-O"; then
            codesign --force --timestamp --options runtime --entitlements "$ENT" --sign "$IDENTITY" "$f"
        fi
    done
    codesign --force --timestamp --options runtime --entitlements "$ENT" --sign "$IDENTITY" "$APP"
fi
codesign --verify --deep --strict "$APP"

# --- 4. Disk image -----------------------------------------------------------------------------------------
STAGE="$OUT/dmg"
rm -rf "$STAGE"
mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
cat > "$STAGE/Read me first.txt" <<TXT
$APP_NAME $VERSION (macOS, $ARCH)

Drag the app onto the Applications folder.

On the first start the app downloads its Python components (PyTorch, Ultralytics, OpenCV, ...) into
~/Library/Application Support/kdenlive-blur-gui - about 1 GB, internet needed once.

If macOS says that the app cannot be opened because the developer cannot be verified (the app is not
notarized by Apple unless the release says so): open System Settings > Privacy & Security, scroll down and
click "Open Anyway" - or run this once in the Terminal:
    xattr -dr com.apple.quarantine "/Applications/$APP_NAME.app"
TXT
rm -f "$DMG"
n=0
until hdiutil create -volname "$APP_NAME $VERSION" -srcfolder "$STAGE" -ov -format UDZO "$DMG"; do
    n=$((n + 1))
    [ "$n" -lt 4 ] || { echo "hdiutil failed" >&2; exit 1; }
    echo "hdiutil failed (the disk is sometimes busy) - retrying"; sleep 5
done
[ "$IDENTITY" = "-" ] || codesign --force --timestamp --sign "$IDENTITY" "$DMG"

# --- 5. Notarization (only with Apple credentials) ---------------------------------------------------------
if [ "$IDENTITY" != "-" ] && [ -n "${APPLE_ID:-}" ] && [ -n "${APPLE_TEAM_ID:-}" ] && [ -n "${APPLE_APP_PASSWORD:-}" ]; then
    echo "==> Notarizing (this can take a few minutes)"
    xcrun notarytool submit "$DMG" --apple-id "$APPLE_ID" --team-id "$APPLE_TEAM_ID" --password "$APPLE_APP_PASSWORD" --wait
    xcrun stapler staple "$DMG"
fi

echo "Built $DMG"
