# LYD Robo3D R1 Plus — Arduino IDE source package

**Development candidate: NOT tested on physical hardware.**
Do not upload until the printer-specific pre-flash checks and recovery plan
in `VALIDATION.md` have been completed.

Use the current v0.2.1 candidate, not a previously downloaded v0.1 or v0.2 archive.
The headless AVR host notification hotfix is already applied to the exported sketch; see PATCHES.md.
Read the included COMPATIBILITY.md and VALIDATION.md before uploading.

This package is the full Arduino sketch for Marlin 2.1.3, with the LYD Robo
R1 Plus configuration already applied. The CI artifact includes an Arduino CLI
verification log. No editing or importing individual
configuration files is required. Keep the `Marlin` directory intact.

## Linux setup using Arduino IDE 2 (Flatpak)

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

## Build in Arduino IDE 2

1. Extract the GitHub Actions artifact ZIP into a normal writable directory.
2. Install Arduino IDE 2 from https://www.arduino.cc/en/software or use the Flatpak setup above.
3. In Boards Manager, install **Arduino AVR Boards**, version **1.8.6**.
4. Open the extracted `Marlin/Marlin.ino` (not `Configuration.h`, and not the ZIP).
5. In Tools > Board > Arduino AVR Boards, select **Arduino Mega or Mega 2560**.
   If Tools > Processor is shown, choose **ATmega2560 (Mega 2560)**.
6. Click **Verify** (the checkmark) to compile without touching the printer.
   Check that the build finishes without errors and fits in flash and RAM.
   No external Arduino libraries are required by this baseline configuration.

## Upload only after pre-flash validation

1. Read `VALIDATION.md`. Confirm the physical controller, heater/thermistor
   mapping, endstop wiring and mechanical limits. Preserve a verified copy
   of the original SRAMP firmware and EEPROM settings and a recovery procedure.
2. Stop any print, cool the printer, and disconnect OctoPrint from the printer.
   Disconnect the Raspberry Pi's USB connection. Connect the Mega controller
   to your computer with a USB data cable. Do not have two hosts access it.
3. In Tools > Port select the Arduino Mega's actual USB serial device.
   On Linux this is typically `/dev/ttyACM0`; identify it rather than assuming
   the number. If access is denied, check serial-device permissions.
4. Use the ordinary **Upload** button. Do not use Burn Bootloader or Upload
   Using Programmer. The bootloader upload speed is chosen by the board
   definition; the firmware's runtime serial speed is **250000**.
5. Once upload completes, disconnect the computer, reconnect OctoPrint
   at 250000 baud and follow the supervised commissioning sequence in
   `VALIDATION.md`. Do not start a print immediately. The legacy `M565`
   offset must not be copied automatically to the new `M851` convention.

Arduino IDE compiles the sketch again; it does not upload the other workflow's
precompiled HEX directly. For a precompiled image, use a suitable AVR flashing
utility and a verified recovery procedure. PlatformIO remains the preferred
Marlin build method; a separate compiled artifact is available from the
same workflow.

## Source integrity and provenance

The package is generated from the upstream commit recorded in `upstream.lock`.
On Linux, from the extracted package root, run `sha256sum -c config-sha256.txt`
to verify the two configuration headers. The original Marlin license and
upstream README are included.
