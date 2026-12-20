# LYD Robo 3D R1 Plus firmware

This directory contains the Robo 3D R1 Plus printer firmware project.

## Status

**Development reference only — do not flash yet.** The supplied printer-specific Marlin 1.1.9 source is the reference baseline. A modern Marlin port has not yet been built or tested against the physical printer.

## Hardware identified

- USB controller: Arduino Mega 2560 R3 (`2341:0042`, CDC ACM)
- Expected MCU: ATmega2560, 16 MHz, 8 KB SRAM
- Board selected in reference: `BOARD_RAMPS_14_EFB` (verify physical board)
- Single extruder; thermistor types `1` for hotend and bed in reference
- Reference serial speed: `250000` baud (confirm OctoPrint setting)
- Reference bed leveling: 3 x 3 bilinear, fixed probe via Z-min endstop, safe Z homing
- Reference build volume: 220 x 220 x 200 mm (verify mechanical limits)

## Source of truth

The user-supplied archive `ROBO3DR1PLUSV1.1.9.zip` is the reference for the original printer configuration. See `reference.md` for extracted key settings and the current SRAMP EEPROM calibration. The original ZIP is intentionally not copied here: it contains a full Marlin distribution, additional unrelated configurations, and macOS metadata. Preserve the original archive separately until the port is completed.

## Planned layout

- `reference.md`: documented baseline and unresolved hardware details
- `marlin/`: printer-specific `Configuration.h` and `Configuration_adv.h` overrides for a pinned upstream Marlin release (not implemented yet)
- `scripts/`: repeatable build and firmware validation tooling (not implemented yet)

## Safety and next steps

1. Confirm physical board, endstop wiring, driver types, thermistors, and actual build volume.
2. Pin an upstream stable Marlin version and port the reference configuration, checking changed option names and semantics.
3. Compile for `mega2560` and review flash and SRAM use; verify every safety-critical option.
4. Test temperature reporting, endstops, homing, probing direction, bed leveling, heater controls, and motion with supervision before the first print.
5. Back up the current EEPROM settings and preserve a recovery path before flashing. Current SRAMP `M565 Z-1.1` must not be transferred blindly to modern Marlin `M851`.

No firmware binaries have been produced or flashed by this initial commit.
