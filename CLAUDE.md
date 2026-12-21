# Notes for Claude

The owner (Олексій) does not edit versions or publish releases by hand: every change and every
release goes through a session with Claude. Follow this checklist each time.

## Releasing a new version

1. **Version.** In `app/Cinetic.app/Contents/Info.plist` raise `CFBundleShortVersionString` and
   `CFBundleVersion` (e.g. 1.0 → 1.1). Ask the owner which number if the change is not obviously a fix.
2. **Tests.** `~/.venvs/cinetic/bin/python -m pytest -q` must pass;
   `zsh -n app/Cinetic.app/Contents/Resources/setup.sh` must be clean.
3. **DMG.** `./scripts/release.sh` → `dist/Cinetic-<version>.dmg` and `.sha256`.
   Mount it, copy the app out, open it and check the window starts (then stop only that copy).
4. **First-run setup, when `setup.sh` or `requirements.txt` changed:** run it against an empty
   temporary home, without dialogs and without the system tools on PATH:
   ```bash
   HOME=/tmp/cin-home CINETIC_SETUP_YES=1 CINETIC_BASE_PATH=/usr/bin:/bin:/usr/sbin:/sbin \
     ~/Library/Caches/cinetic-release/stage/Cinetic.app/Contents/Resources/setup.sh
   ```
   It must end with exit code 0; then delete `/tmp/cin-home` (~1.7 GB).
   `claude auth login` is not covered by this test: never sign the owner out to test it.
5. **Commit and push** to `main` (message: what changed for the user).
6. **Draft release.** `gh release create v<version> --draft --target main` with the DMG and its
   `.sha256`. Release notes: what's new, install steps, that a paid Claude plan (Pro, Max or higher)
   or a Console API key is required, the macOS "could not verify" warning and how to open the app
   anyway (macOS 15+: System Settings → Privacy & Security → Open Anyway; macOS 13–14:
   Control-click → Open), the `/usr/bin/xattr -dr com.apple.quarantine` fallback, what the first
   start installs, links to the manuals.
7. **Publish only after the owner says yes**: `gh release edit v<version> --draft=false --latest`.
   Then download the DMG from GitHub and compare its SHA-256 with `dist/…sha256`.
8. **Owner's own copy** (`~/Applications/Cinetic.app`): refresh it with `./scripts/install.sh`
   only if he asks; his running copy must not be stopped without asking.

## Other rules

- User-visible text exists in 6 languages (UA, EN, DE, FR, IT, ES): `ui/index.html`, the dialogs in
  `setup.sh`, `docs/manual.*.md`, `docs/first-launch.txt`. Change all six together.
- In-code comments are in English.
