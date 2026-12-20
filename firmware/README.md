# LYD Robo 3D R1 Plus firmware

## Development candidate — not hardware validated

This is the v0.2.1 patched firmware based on the v0.2 audited source configuration for the Robo R1 Plus,
based on the stable [Marlin 2.1.3 release](https://github.com/MarlinFirmware/Marlin/releases/tag/2.1.3).
It is intended for the printer's Arduino Mega 2560 / RAMPS 1.4 EFB controller
and an OctoPrint host at 250000 baud. Do not flash until the hardware and
rollback procedure have been verified. No printer has been flashed or tested
as part of this commit.

**v0.2.1 supersedes v0.2 and v0.1.** Use a successful workflow artifact from the current patched source. See [PATCHES.md](PATCHES.md) for the headless notification fix. Printer configuration is unchanged. The [historical v0.1 build](artifacts/v0.1/BUILD.md) is retained for provenance only; do not flash it. See the [compatibility audit](COMPATIBILITY.md) for the changes and verification results.

## Source and build

- `upstream.lock`: pins the upstream firmware release and exact commit,
  PlatformIO Core, Arduino CLI and AVR core versions, and build targets.
- `marlin/Configuration.h` and `marlin/Configuration_adv.h`: complete,
  printer-specific Marlin configuration headers, adapted from the official
  Robo3D R1+ example on `release-2.1.3`.
- `patches/` and `PATCHES.md`: audited source-level maintenance fixes.
- `build.sh`: obtains the exact upstream firmware source into an isolated
  build directory, verifies its commit, applies these headers and the explicit source patch, builds the
  `mega2560` firmware, stages HEX, ELF, logs and SHA-256 checksums, and
  exports a complete Arduino-compatible source package.
- `scripts/`: text and effective AVR configuration regression checks, Intel HEX validation, Arduino
  source packaging and Arduino CLI verification.
- `ARDUINO.md`: Arduino IDE compile and upload instructions.
- `reference.md`: original Marlin 1.1.9 and SRAMP settings and evidence.
- `COMPATIBILITY.md`: stock-hardware compatibility audit and verified pin map.
- `VALIDATION.md`: mandatory hardware commissioning and rollback plan.

Upstream firmware source is fetched at build time, rather than duplicated
in this repository. The two edited headers retain the upstream copyright
and GPL-3.0-or-later notices; the matching upstream license is included.

### Automatic build (GitHub Actions)

1. Open [Actions → Build Robo R1 Plus firmware](https://github.com/lydiaperspective/lyd-robo3d-r1-plus/actions/workflows/firmware.yml).
2. Select **Run workflow**, choose `main`, then start the run. Pushes and pull
   requests with changes under `firmware/` also build automatically.
3. Open the completed run and scroll to **Artifacts**.
4. Download the artifact for your preferred method:

   | Artifact (downloaded as a ZIP) | Contents / use |
   | --- | --- |
   | `robo-r1plus-arduino-ide-unvalidated` | Full `Marlin/Marlin.ino` sketch, configured headers, instructions, license, checksum and Arduino CLI verification log and hotfix source. Extract the ZIP and open `Marlin/Marlin.ino` in Arduino IDE 2. |
   | `robo-r1plus-mega2560-unvalidated` | Precompiled PlatformIO HEX and ELF, checksum, source lock and build log. For an AVR flashing utility, not the normal Arduino IDE Upload button. |
   | `robo-r1plus-build-logs` | Build and verification logs for troubleshooting. |

The source artifact is uploaded only after compiling its exported sketch with
Arduino CLI and the pinned Arduino AVR Boards core; the precompiled HEX comes
from the independently verified PlatformIO build. Neither workflow flashes a
printer. Both are **development candidates**, not hardware-approved releases.

For Arduino IDE use [ARDUINO.md](ARDUINO.md) and complete
[VALIDATION.md](VALIDATION.md) before uploading. Arduino IDE builds the source
again; it does not directly upload the precompiled HEX.

### Linux setup using Arduino IDE 2 (Flatpak)

Install the community-maintained Arduino IDE 2 package from Flathub:

```bash
flatpak install flathub cc.arduino.IDE2
```

Before flashing, stop any print, let the printer cool, disconnect it from
OctoPrint and unplug the Raspberry Pi's USB cable. Connect the Mega to your
desktop using a USB data cable. Identify the actual serial device and its group:

```bash
ls -l /dev/ttyACM* /dev/ttyUSB* 2>/dev/null
id -nG
```

The Robo's Arduino Mega normally appears as `/dev/ttyACM0` (the number may
differ). Add your desktop user to the group shown by the device, if needed.
On Arch-based systems this is usually `uucp`:

```bash
sudo usermod -aG uucp "$USER"
```

On Debian, Ubuntu and usually Fedora it is `dialout` instead:

```bash
sudo usermod -aG dialout "$USER"
```

Use only the command matching your device's group. **Log out and log back in**
to activate the new membership, then check `id -nG` again.

Check the Flatpak application's access to devices:

```bash
flatpak info --show-permissions cc.arduino.IDE2
```

If the output already includes `devices=all;`, no additional override is
needed. If device access is missing and the port is not visible in the IDE,
grant device access to this application:

```bash
flatpak override --user --device=all cc.arduino.IDE2
```

This override grants broad hardware access to Arduino IDE; it does not
bypass Linux serial-port permissions. Avoid running the IDE as root or
making the serial devices world-writable. Restart the app after changes:

```bash
flatpak run cc.arduino.IDE2
```

In Boards Manager, install **Arduino AVR Boards 1.8.6**. Extract the
`robo-r1plus-arduino-ide-unvalidated` Actions artifact and open
`Marlin/Marlin.ino`. Select Arduino Mega or Mega 2560, processor ATmega2560,
and the actual serial port. Leave the programmer setting unchanged.
Use **Verify** to compile. Only use **Upload** after completing the
pre-flash backup and hardware validation checklist; do not burn the bootloader.

References: [Flathub Arduino IDE 2 package](https://flathub.org/apps/cc.arduino.IDE2),
[Arduino Linux port access troubleshooting](https://support.arduino.cc/hc/en-us/articles/360016495679-Fix-port-access-on-Linux).

### Local build (Linux, Python 3, Git, GNU patch, g++, internet access)

From the repository root:

```bash
python3 -m venv firmware/.venv
source firmware/.venv/bin/activate
source firmware/upstream.lock
python -m pip install "platformio==$PLATFORMIO_VERSION"
bash firmware/build.sh
```

The build does not connect to a printer or upload firmware. If compilation
succeeds, look for `firmware/dist/marlin-2.1.3-*/lyd-robo3d-r1plus-unvalidated.hex`.
The build log contains PlatformIO's flash and SRAM utilization report.
The Arduino IDE package directory is `firmware/dist/arduino-ide-2.1.3-*/`.
Open its `Marlin/Marlin.ino` with Arduino IDE, or verify it locally with
the pinned Arduino CLI and AVR core:

```bash
source firmware/upstream.lock
arduino-cli core update-index
arduino-cli core install "arduino:avr@$ARDUINO_AVR_CORE_VERSION"
bash firmware/scripts/verify_arduino.sh firmware/dist/arduino-ide-2.1.3-XXXXXXXX
```

Replace `XXXXXXXX` with the actual generated directory suffix. Use the CLI
version from `upstream.lock`.

The source manifest also checks the patched Marlin file so the Arduino IDE export and PlatformIO build carry the same correction.

The upstream AVR dependency versions are resolved by Marlin/PlatformIO;
the source revision and PlatformIO Core are pinned, but this is not a
claim of bit-for-bit reproducibility across arbitrary toolchain environments.

## v0.2 configuration decisions

| Setting | Candidate |
| --- | --- |
| Board / target | RAMPS 1.4 EFB / Mega 2560 |
| Serial | Port 0, 250000 baud |
| Drivers | A4988 (physical verification required) |
| X/Y/Z/E steps/mm | 80 / 80 / 800 / 723.38 |
| Max feedrate (mm/s) | 150 / 150 / 5 / 25 |
| Max acceleration (mm/s²) | 1000 / 1000 / 100 / 3000 |
| Print / travel / retraction acceleration | 800 / 1000 / 1000 mm/s² |
| Classic jerk X/Y/Z/E | 8 / 8 / 0.4 / 5 mm/s |
| Bed envelope | 220 × 220 × 200 mm (verify physical limits) |
| Probe | Fixed nozzle-contact switch on Z-min, X/Y offset zero |
| Endstop hit states | X/Y HIGH; Z/probe LOW, translated from the supplied 1.1.9 source |
| Probe Z offset | +1.0 mm **uncalibrated** legacy reference value |
| Bed leveling | Bilinear 3 × 3, center Z safe homing, validated homing endstops |
| Heater sensors | Type 1 for hotend and bed (verify physically) |
| Heater limits | Hotend 275°C fault threshold / 260°C command limit; heated bed 110°C / 100°C |
| Probe failure | Halt on actual G29 probe failure; no automatic retries or recovery moves; detect endstops stuck triggered after homing backoff |
| Protection | Thermal runaway safeguards, watchdog, min/max soft endstops, cold extrusion protection |
| Host protocol | Keepalive, busy while heating, advanced OK, emergency parser, auto temperature reporting |
| Queues | 4 G-code commands, 96-character command buffer, 16 planner blocks for headless build |
| UART buffers | RX 128 bytes, TX 64 bytes |
| EEPROM | Enabled; new firmware defaults must be initialized after backing up legacy firmware |
| Optional features | Linear advance, input shaping, FT Motion, and SD support disabled initially |

These settings favor reliability and conservative motion over speed.
Do not copy the SRAMP `M201` zero limits or directly translate its
`M565 Z-1.1` into an `M851` command. The new offset must be measured on the
physical printer. The reference's Z-min software travel of -1 mm was changed
to 0 for normal commanded motion; use the new calibration process rather
than forcing the nozzle below the bed.

## Provenance

- [Marlin 2.1.3 source at pinned revision](https://github.com/MarlinFirmware/Marlin/tree/1f3bcf236341b088251353026ab3757dd101e4d4)
- [Upstream Robo3D R1+ configuration](https://github.com/MarlinFirmware/Configurations/tree/release-2.1.3/config/examples/Robo3D/R1%2B)
  (original Configuration.h blob 32515f2cb35524d618dc8ddd9fc202e28dca4402;
  Configuration_adv.h blob 698ef181ada062b0d1712fb9d79a94169486a3b6)
- User-provided `ROBO3DR1PLUSV1.1.9.zip` and current SRAMP calibration/readouts
  documented in `reference.md`.

The intermittent print freeze remains unconfirmed. This migration does not
prove a firmware defect or guarantee a fix. Collect OctoPrint serial and host
logs during long-duration validation.
