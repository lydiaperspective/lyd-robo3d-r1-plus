# LYD Robo3D R1 Plus — Arduino IDE source package

**Development candidate: NOT tested on physical hardware.**
Do not upload until the printer-specific pre-flash checks and recovery plan
in `VALIDATION.md` have been completed.

This package is the full Arduino sketch for Marlin 2.1.3, with the LYD Robo
R1 Plus configuration already applied. The CI artifact includes an Arduino CLI
verification log. No editing or importing individual
configuration files is required. Keep the `Marlin` directory intact.

## Build in Arduino IDE 2

1. Extract the GitHub Actions artifact ZIP into a normal writable directory.
2. Install Arduino IDE 2 from https://www.arduino.cc/en/software.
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
