#!/usr/bin/env bash
# Build only. This script never connects to or flashes a printer.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The lock file is part of this trusted source checkout.
source "$root/upstream.lock"

python3 "$root/scripts/check_config.py"
python3 - "$PLATFORMIO_VERSION" <<'PY'
from importlib.metadata import version, PackageNotFoundError
import sys
try:
    installed = version("platformio")
except PackageNotFoundError:
    installed = None
if installed != sys.argv[1]:
    raise SystemExit(f"Install PlatformIO {sys.argv[1]} in your active Python environment (found {installed})")
PY

mkdir -p "$root/.build" "$root/dist"
build="$(mktemp -d "$root/.build/marlin.XXXXXXXX")"
src="$build/source"
out="$root/dist"
echo "Working directory: $build"
git clone --depth 1 --branch "$MARLIN_VERSION" https://github.com/MarlinFirmware/Marlin.git "$src"
actual="$(git -C "$src" rev-parse HEAD)"
if [[ "$actual" != "$MARLIN_COMMIT" ]]; then
    echo "Upstream commit mismatch: expected $MARLIN_COMMIT, got $actual" >&2
    exit 1
fi
cp "$root/marlin/Configuration.h" "$root/marlin/Configuration_adv.h" "$src/Marlin/"
bash "$root/scripts/apply_source_patches.sh" "$src" 2>&1 | tee "$build/source-patches.log"
python3 "$root/scripts/test_headless_notification_dispatch.py" "$src" | tee -a "$build/source-patches.log"
# Keep the upstream build system, toolchain selection and sanity checks intact.
# The pinned PlatformIO Core version is checked above; registry package availability
# and upstream toolchain dependency constraints still apply.
python3 -m platformio run --project-dir "$src" --environment "$BUILD_ENV" 2>&1 | tee "$build/build.log"
hex="$src/.pio/build/$BUILD_ENV/firmware.hex"
elf="$src/.pio/build/$BUILD_ENV/firmware.elf"
test -s "$hex" && test -s "$elf"

# Verify Intel HEX records and the Mega 2560 application flash boundary.
python3 "$root/scripts/check_hex.py" "$hex"
# Inspect the actual AVR preprocessor macros after Marlin resolves board pins
# and conditional features. Fail the build if the stock hardware contract drifts.
python3 -m platformio run --project-dir "$src" --environment "$BUILD_ENV" -t compiledb
python3 "$root/scripts/check_effective_config.py" "$src" | tee "$build/compatibility.log"
# Publish a uniquely named local output directory only after a successful build.
staged="$(mktemp -d "$out/.candidate.XXXXXXXX")"
cp "$hex" "$staged/lyd-robo3d-r1plus-unvalidated.hex"
cp "$elf" "$staged/firmware.elf"
cp "$build/build.log" "$staged/build.log"
cp "$build/compatibility.log" "$staged/compatibility.log"
cp "$build/source-patches.log" "$staged/source-patches.log"
cp -r "$root/patches" "$staged/"
cp "$root/PATCHES.md" "$staged/"
(cd "$src" && sha256sum Marlin/src/lcd/marlinui.cpp) > "$staged/patched-source-sha256.txt"
cp "$root/COMPATIBILITY.md" "$root/VALIDATION.md" "$root/reference.md" "$staged/"
cp "$root/upstream.lock" "$staged/upstream.lock"
(
    cd "$root"
    sha256sum marlin/Configuration.h marlin/Configuration_adv.h patches/0001-headless-host-notification-flash-strings.patch
) > "$staged/config-sha256.txt"
(
    cd "$staged"
    sha256sum lyd-robo3d-r1plus-unvalidated.hex firmware.elf > SHA256SUMS
)
# Package the pinned source and the same explicit hotfix separately for Arduino IDE. Never copy
# PlatformIO's generated files or the working tree into the source artifact.
arduino_staged="$(mktemp -d "$out/.arduino.XXXXXXXX")"
bash "$root/scripts/package_arduino.sh" "$src" "$arduino_staged"
name="marlin-${MARLIN_VERSION}-${build##*.}"
arduino_name="arduino-ide-${MARLIN_VERSION}-${build##*.}"
mv "$staged" "$out/$name"
mv "$arduino_staged" "$out/$arduino_name"
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    printf 'compiled_dir=%s\narduino_dir=%s\n' "$out/$name" "$out/$arduino_name" >> "$GITHUB_OUTPUT"
fi
echo "Build complete: $out/$name"
echo "Arduino IDE package: $out/$arduino_name"
echo "Development artifacts only; hardware validation is required before flashing."
