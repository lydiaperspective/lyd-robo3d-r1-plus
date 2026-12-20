#!/usr/bin/env bash
# Export an Arduino IDE sketch from the same pinned source/configuration as the
# PlatformIO build. No printer is connected or flashed.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$root/upstream.lock"
if [[ $# -ne 2 ]]; then
    echo "Usage: $0 <upstream Marlin checkout> <empty output directory>" >&2
    exit 2
fi
src="$1"
dest="$2"
[[ "$(git -C "$src" rev-parse HEAD)" == "$MARLIN_COMMIT" ]] || {
    echo "Marlin source revision does not match upstream.lock" >&2
    exit 1
}
mkdir -p "$dest"
if [[ -n "$(find "$dest" -mindepth 1 -print -quit)" ]]; then
    echo "Arduino package destination must be empty: $dest" >&2
    exit 1
fi

# Export tracked files from the verified commit, not the build working tree.
# This excludes .git, .pio, generated files and other local build state.
git -C "$src" archive --format=tar "$MARLIN_COMMIT" Marlin LICENSE README.md | tar -xf - -C "$dest"
cp "$root/marlin/Configuration.h" "$root/marlin/Configuration_adv.h" "$dest/Marlin/"
bash "$root/scripts/apply_source_patches.sh" "$dest"
cp -r "$root/patches" "$dest/"
cp "$root/PATCHES.md" "$dest/"
cp "$root/ARDUINO.md" "$dest/README-FIRST.md"
cp "$root/VALIDATION.md" "$dest/VALIDATION.md"
cp "$root/COMPATIBILITY.md" "$dest/COMPATIBILITY.md"
cp "$root/reference.md" "$dest/reference.md"
cp "$root/upstream.lock" "$dest/upstream.lock"
(
    cd "$dest"
    test -s Marlin/Marlin.ino
    test -d Marlin/src
    sha256sum Marlin/Configuration.h Marlin/Configuration_adv.h Marlin/src/lcd/marlinui.cpp patches/0001-headless-host-notification-flash-strings.patch > config-sha256.txt
    sha256sum -c config-sha256.txt
)
echo "Arduino IDE source package: $dest"
