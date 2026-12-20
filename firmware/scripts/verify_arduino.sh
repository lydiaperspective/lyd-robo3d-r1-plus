#!/usr/bin/env bash
# Compile the exported Arduino IDE sketch without uploading it.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$root/upstream.lock"
if [[ $# -ne 1 ]]; then
    echo "Usage: $0 <Arduino IDE package directory>" >&2
    exit 2
fi
package="$(cd "$1" && pwd)"
command -v arduino-cli >/dev/null
arduino-cli version | grep -F "Version: $ARDUINO_CLI_VERSION"
arduino-cli core list | awk -v version="$ARDUINO_AVR_CORE_VERSION" '
  $1 == "arduino:avr" && $2 == version { found=1 }
  END { exit !found }
'
(
    cd "$package"
    sha256sum -c config-sha256.txt
)
mkdir -p "$root/.build"
build="$(mktemp -d "$root/.build/arduino-verify.XXXXXXXX")"
# Use the same board and default flags as Arduino IDE's normal Verify action.
arduino-cli compile --fqbn "$ARDUINO_FQBN" --build-path "$build" --warnings default "$package/Marlin" 2>&1 | tee "$build/arduino-verify.log"
python3 "$root/scripts/check_hex.py" "$build/Marlin.ino.hex"
cp "$build/arduino-verify.log" "$package/arduino-verify.log"
echo "Arduino IDE-compatible build passed. No hardware upload performed."
