# Validation and rollback — v0.2 / v0.2.1

This list is a commissioning gate, not a request to flash an attached printer.
Do not use a development build for unattended prints.

## Before flashing

- Confirm the physical controller is RAMPS 1.4 EFB on an ATmega2560, the
  connected heater/fan outputs match the board, A4988 drivers are actually
  installed, and both thermistors match Marlin type 1. USB identification
  alone does not confirm these details.
- Verify the stock nozzle-contact switches, their wiring and polarity,
  the direction of each motor, leadscrew steps, and physical clearance.
- Record existing SRAMP `M115`, `M503`, baud rate, slicer profile and
  OctoPrint configuration. Obtain a known-working SRAMP firmware image or
  source and a recovery procedure. If making an AVR flash/EEPROM backup,
  verify the readback and preserve it offline before writing anything.
- Obtain a successful Mega 2560 build, inspect compile warnings and memory
  utilization (8 KiB SRAM total; leave generous stack/runtime headroom),
  and verify the SHA256SUMS file. The HEX validator checks record integrity
  and the application flash boundary; it cannot establish hardware safety.
- Disconnect OctoPrint before any later supervised flashing operation.
  No build script in this repository flashes the controller.

## First power-on after a verified flash

1. With heaters off and motion stopped, connect at 250000 baud. Confirm
   `M115` identifies Marlin 2.1.3 and the LYD Robo3D R1+ machine name.
2. Initialize the new Marlin settings with `M502` only after the old
   EEPROM backup is secured. Inspect `M503`; do not restore the SRAMP
   EEPROM or motion commands over the new settings. Save via `M500` only
   once the settings are verified.
3. Use `M105` to check that both temperatures are plausible at ambient,
   with heater targets zero. Stop if either sensor is wrong.
4. With the carriage mechanically clear and stationary, test `M119` with
   each endstop released and pressed. X/Y must change from open to triggered.
   Check both Z switch mechanisms according to their actual shared wiring;
   the Z input must correctly change state without relying on a bed crash.
   Any disagreement requires correcting the configuration/wiring before homing.
5. Only after direction and switch checks, supervise initial homing and
   probing with a physical power cutoff in reach. Test X/Y first, then
   center Z homing and the 3×3 leveling grid. In v0.2.1, verify the settings
   stored notification is plain readable text, without corrupt bytes. The probe and homing safeguards
   are not a substitute for supervising these tests. Stop immediately on incorrect
   direction, continued movement after switch contact, or other anomalies.
6. Calibrate the Z offset with the Marlin `M851` convention; do not assume
   SRAMP's `M565` value or the reference +1 mm is correct. Measure and
   verify nozzle clearance before the first extrusion. Save verified
   calibration and recheck it after a restart.
7. Supervise one heater at a time, starting with modest targets, and check
   that only the commanded heater warms and its corresponding sensor responds.
   Check independent heater control, temperature stability, fans, and
   thermal safety under supervision. Tune PID if needed only after
   verifying heater/thermistor mappings. Never defeat thermal protection
   or deliberately induce an uncontrolled thermal fault.
8. Verify XYZ travel, extrusion calibration, a small first-layer test,
   then a short print. Progress to dense-support and multi-hour supervised
   tests while collecting serial logs, temperature data, and host logs.

## Slicer migration

Use absolute XYZ (`G90`) and match the slicer's actual extrusion mode
(`M83` for relative extrusion or `M82` for absolute). Once the printer has
passed the homing/probing validation, the normal Marlin sequence is `G28`
then `G29` after preheating the bed. Remove legacy `M565` from start G-code;
use the verified, saved M851 offset instead. Do not run movement/heater
start G-code until hardware commissioning is complete.

## Rollback

If unexpected resets, switch behavior, motion, heater responses or serial
failures occur, abort, disable heat safely and stop the test. Record
OctoPrint and firmware logs. Restore the verified known-working firmware
and its matching settings using the previously tested recovery procedure;
do not silently reuse incompatible EEPROM contents. No automatic restart
or resume-on-reset behavior is included.
