# Robo 3D R1 Plus firmware reference

## Evidence

- User-supplied `ROBO3DR1PLUSV1.1.9.zip`: `ROBO3DR1PLUSV1.1.9/Configuration.h` and `Configuration_adv.h` (Marlin 1.1.9 source).
- Serial responses from the currently installed firmware (`M115`, `M503`, `M105`, `M114`, `M119`).
- Raspberry Pi `lsusb` reports `2341:0042 Arduino SA Mega 2560 R3 (CDC ACM)`.

## Marlin 1.1.9 reference values

| Item | Reference value |
| --- | --- |
| Board | `BOARD_RAMPS_14_EFB` |
| Serial port | `0` |
| Baud rate | `250000` |
| Hotend thermistor | `TEMP_SENSOR_0 1` |
| Bed thermistor | `TEMP_SENSOR_BED 1` |
| Build volume | `220 x 220 x 200 mm` |
| Steps/mm X,Y,Z,E | `80, 80, 800, 800` |
| Max feedrate X,Y,Z,E (mm/s) | `300, 300, 15, 25` |
| Max acceleration X,Y,Z,E (mm/s^2) | `3000, 3000, 100, 10000` |
| Print acceleration (mm/s^2) | `500` |
| Z-min inversion | `true` |
| Z-probe inversion | `true` |
| Probe wiring | `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN` |
| Probe type | `FIX_MOUNTED_PROBE` |
| Probe offsets X,Y,Z (mm) | `0, 0, 1` |
| Leveling | `AUTO_BED_LEVELING_BILINEAR`, 3 x 3 |
| Z safe homing | Enabled |
| Command buffer | `BUFSIZE 4` |
| Max G-code command size | `MAX_CMD_SIZE 96` |
| Serial TX buffer | `TX_BUFFER_SIZE 0` |

The values above are from the supplied reference source, not assertions that the current physical machine exactly matches them.

## Running SRAMP firmware response

`M115`: `Marlin V1 like, SRAMP V1.0`; `MACHINE_TYPE:Mendel`; `EXTRUDER_COUNT:1`.

`M503`:

```gcode
M92 X80.00 Y80.00 Z800.00 E723.38
M203 X500.00 Y500.00 Z5.00 E25.00
M201 X0.00 Y0.00 Z0.00 E0.00
M204 S1300.00 T3000.00
M205 S0.00 T0.00 B0.00 X17.00 Z0.40 E5.00
M206 X0 Y0 Z0
```

The `M201` zeros are suspicious, but SRAMP may interpret/report these differently from standard Marlin. Do not carry over zero limits into new firmware without investigating.

The user reported improved first layers with `M565 Z-1.1` in existing SRAMP firmware. This value is not necessarily equivalent to Marlin 2.x `M851`; determine probe direction, trigger positions, and actual nozzle-to-bed offset during validation.

At home with the hotend touching the bed, `M114` returned `X:0.00 Y:0.00 Z:-1.00 E0.00`, and `M119` reported x_min, y_min, and z_min `TRIGGERED`.

## Additional SRAMP source comparison

The public [SRAMP R1 Plus source](https://github.com/ctkjose/R1PLUSFIRMWARE) uses the same firmware identification string as the installed firmware, stock RAMPS EFB pin assignments, type-1 thermistor tables, and a 110°C bed overtemperature limit. It is corroborating evidence, not a verified copy of the installed binary.

## Outstanding verification

- Physical RAMPS/Arduino wiring and installed stepper drivers.
- Owner confirmed the original controller, hotend, thermistors and two Z-probe switches and presence of the factory heated bed on 2026-12-20. Physical wiring, driver identification and probe behavior remain to be verified.
- Actual OctoPrint baud rate and usable bed envelope.
- Existing firmware recovery path and EEPROM backup.
- Cause of the intermittent long-print freeze; no diagnosis established yet.

## Porting policy

Use an upstream Marlin release pinned by commit/tag. Carry only validated Robo R1 Plus configuration overrides and an explicit changelog. Keep watchdog, thermal safeguards, stop conditions, and host communication functionality in scope, but do not label an uncompiled configuration as flash-ready. Build/test before publishing any HEX file.
