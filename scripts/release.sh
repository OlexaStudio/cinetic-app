#!/bin/zsh
# Builds Cinetic as a ready-to-install .dmg for GitHub Releases: the app, a read-me about the
# first launch, licenses and a link to /Applications. The app installs what it needs itself
# on the first start (Contents/Resources/setup.sh), so the disk image is small.
# Usage: ./scripts/release.sh      → dist/Cinetic-<version>.dmg
set -euo pipefail
REPO="${0:A:h:h}"
VERSION="$(/usr/libexec/PlistBuddy -c 'Print CFBundleShortVersionString' "$REPO/app/Cinetic.app/Contents/Info.plist")"
WORK="$HOME/Library/Caches/cinetic-release"
DIST="$REPO/dist"
STAGE="$WORK/stage"

rm -rf "$STAGE" && mkdir -p "$STAGE/Licenses" "$DIST"
rsync -a --exclude '__pycache__' --exclude '*.pyc' --exclude 'ui/theme.js' "$REPO/app/Cinetic.app" "$STAGE/"
APP="$STAGE/Cinetic.app"
cp "$REPO/requirements.txt" "$APP/Contents/Resources/"
chmod +x "$APP/Contents/MacOS/Cinetic" "$APP/Contents/Resources/setup.sh"
find "$APP" -exec /usr/bin/xattr -c {} +
# Ad-hoc signature. Without an Apple Developer ID macOS asks for "Open Anyway" once (see the read-me)
codesign --force --deep -s - "$APP"
codesign --verify --deep --strict "$APP"

cp "$REPO/LICENSE" "$STAGE/Licenses/Cinetic — MIT License.txt"
cp "$REPO/CREDITS.md" "$STAGE/Licenses/Credits.md"
cp "$REPO/docs/first-launch.txt" "$STAGE/Read me — first launch.txt"
ln -s /Applications "$STAGE/Applications"

DMG="$DIST/Cinetic-$VERSION.dmg"
rm -f "$DMG"
hdiutil create -volname "Cinetic $VERSION" -srcfolder "$STAGE" -fs HFS+ -format ULFO -ov "$DMG" >/dev/null
shasum -a 256 "$DMG" | tee "$DMG.sha256"
echo "Ready: $DMG ($(du -h "$DMG" | cut -f1))"
