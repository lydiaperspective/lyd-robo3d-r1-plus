# Stock Robo R1 Plus compatibility audit — v0.2

The v0.2.1 headless notification hotfix changes no configuration settings; see
[PATCHES.md](PATCHES.md) for details and its additional verification. The build
statistics below are for the v0.2 configuration audit, not the hotfix.

Scope: Marlin 2.1.3, Arduino Mega 2560 / RAMPS 1.4 EFB, original Robo R1 Plus
controller, thermistors, hotend, two nozzle-contact Z switches, and heated
bed (owner confirmed stock components). OctoPrint communicates over USB
serial on UART0 at 250000 baud. This is a software audit, not a hardware
certification. **Do not use the superseded v0.1 HEX or source ZIP.**

## Hardware compatibility

The uploaded Marlin 1.1.9 R1 Plus reference and user's running SRAMP
M115/M503/M105/M114/M119 reports were compared against the Marlin 2.1.3
configuration, upstream RAMPS 1.4 pin definitions and conditional feature
selection, and the public SRAMP R1 Plus source. The SRAMP source matches the
reported identification string but is not a readback of the installed binary.

| Component | Effective configuration |
| --- | --- |
| MCU / board | ATmega2560, RAMPS 1.4 EFB |
| X step / direction / enable | D54 / D55 / D38 |
| Y step / direction / enable | D60 / D61 / D56 |
| Z step / direction / enable | D46 / D48 / D62 |
| E0 step / direction / enable | D26 / D28 / D24 |
| Drivers | Four A4988-style channels; enable active LOW; one driver for the two Z motors |
| Motor direction inversion X/Y/Z/E0 | true / false / true / false |
| X-min / Y-min / Z-min | D3 / D14 / D18; all pullups enabled |
| Endstop hit states | X/Y HIGH; Z LOW |
| Probe | Fixed, shared Z-min D18 input, LOW hit state, no servo or dedicated probe input |
| Hotend heater | D10 |
| Heated bed | D8 |
| Part cooling fan | D9, one software-controlled fan |
| Hotend thermistor / bed thermistor | A13 / A14 (analog channels), both Marlin type 1 |
| Axis steps/mm X/Y/Z/E | 80 / 80 / 800 / 723.38, matches current M503 |

D14 (Y endstop) and analog A14 (bed thermistor) are different Mega pins.
The board also defines a dedicated probe pin D32, but Marlin does not use
it in this shared-Z-min configuration. The two original Z motors and two
switches are not treated as independently addressable Z axes.

The original R1 Plus includes a heated bed; both heater and sensor are
enabled. No configuration-controlled additional hotend/controller fan is
assumed; retain the factory cooling wiring and verify that the hotend
heatsink fan and electronics cooling operate before heating.

The 220 × 220 × 200 mm working envelope matches the supplied reference,
deliberately smaller than the nominal factory build volume. Do not expand
it until actual safe travel is measured. Keep the slicer envelope in sync.

## Safety and reliability changes from v0.1

- Decrease the bed overtemperature threshold from 150°C to 110°C, matching
  the public SRAMP R1 Plus source. Marlin reserves 10°C bed overshoot margin,
  so the configured maximum commanded bed target is 100°C, not 110°C.
  Bed presets are now 60°C / 100°C; slicer-provided temperatures are unchanged.
- Retain the 275°C hotend overtemperature threshold and 15°C overshoot
  margin (260°C firmware target limit). This is not a recommendation to
  print at that temperature; respect the actual stock hotend and material
  temperature rating.
- Both thermal runaway monitors, heater warm-up watches, cold extrusion
  protection and the MCU watchdog remain enabled.
- Keep homing endstop validation, and detect a stuck-triggered endstop
  after the normal homing backoff. The 3×3 bilinear leveling path now halts
  the printer on actual failed probe measurements; no automatic retry,
  wipe, buzzer, or recovery movement is configured. This does not detect
  every possible malformed G-code or electrical/mechanical failure.
- Verify resolved pin assignments, thermistor types, endstop hit states,
  shared Z input, thermal limits, motor count, and excluded hardware
  against the real AVR compiler's preprocessor definitions in each
  PlatformIO build. The build fails on incompatibilities.

## Disabled / not assumed

No LCD or SD reader, filament runout/width sensor, BLTouch or servo, extra
extruder, independent Z drivers/endstops, automatic Z-motor alignment,
smart TMC drivers or sensorless homing, software PSU control, additional
controlled fans, power-loss resume, linear advance, input shaping, fixed-time
motion, laser/spindle, or MMU. Some board pin definitions exist for optional
hardware; a pin definition alone does not enable it.

## Calibration and first power-on

The reference uses a +1 mm nozzle-to-probe Z offset; it is **uncalibrated**
for this particular machine. The previous SRAMP M565 Z-1.1 value is
not a drop-in Marlin M851 value. Verify all switch states mechanically with
M119 before moving; check X/Y direction and Z lift, test homing with a physical
power cutoff available, measure the new M851 calibration, and initialize
Marlin EEPROM only after securing the known-good firmware/settings backup.
Follow [VALIDATION.md](VALIDATION.md) in full. Do not intentionally induce a
thermal fault. Test heating separately and only under supervision.

The intermittent print freeze remains unexplained. Host keepalive,
advanced OK, emergency parsing, auto temperature reporting and watchdog
are stock-compatible communication/safety features; none establishes
the cause of the original stall or guarantees that it is fixed.

## Build verification

The audited configuration was built locally with the pinned PlatformIO
Core 6.1.18 and Marlin mega2560 environment on 2026-12-20.

- Static configuration regression checks: PASS.
- Marlin compiler sanity checks and PlatformIO link: PASS.
- Effective AVR pin/feature regression checks: PASS; the same checker
  correctly rejects v0.1 due to its 150°C bed threshold.
- Intel HEX record and application-boundary validation: PASS.
- Application flash: 82,716 / 253,952 bytes (32.6%).
- Static SRAM: 3,000 / 8,192 bytes (36.6%); 5,192 bytes remaining
  before runtime stack/dynamic allocations.
- No compiler warning was observed in the PlatformIO log.
- Full exported Arduino IDE sketch independently compiled: PASS
  (Arduino CLI 1.2.2, Arduino AVR Boards 1.8.6, Mega ATmega2560).
  Intel HEX validation: PASS. Flash 83,726 / 253,952 bytes (33.0%);
  static SRAM 3,000 / 8,192 bytes (36.6%).
  The Arduino toolchain reported the upstream C++17 availability warning
  and a C++14 digit-separator lexical warning in the disabled fixed-time
  motion module. Neither prevented compilation; FT_MOTION remains disabled.

The two configuration header SHA-256 digests are:

```
9ef2a0d05021e354e043a7ed3dedb171072ae2720f0d88fc9ea2dd21aa591aa7  Configuration.h
ba93ae31f824f74cf089c761db6e67795f231b9d24ced03658e1ff12f4cbdb9d  Configuration_adv.h
```

The workflow publishes separate compiled and full Arduino IDE source
artifacts; use a successful run from this revision rather than the
superseded v0.1 build. No hardware upload was performed.

## References

- [Robo R1+ RAMPS board wiring diagram](https://help.robo3d.com/hc/en-us/articles/115002569971-R1-RAMPS-Board-Wiring-Diagram)
- [Robo R1+ troubleshooting and heated-bed guidance](https://help.robo3d.com/hc/en-us/articles/115003584291-Troubleshooting-INDEX-R1)
- [Marlin R1+ hardware listing](https://marlinfw.org/docs/appendix/printers/robo3d.html)
- [Marlin source pinned by upstream.lock](https://github.com/MarlinFirmware/Marlin/tree/1f3bcf236341b088251353026ab3757dd101e4d4)
- [Public SRAMP R1 Plus firmware](https://github.com/ctkjose/R1PLUSFIRMWARE)
- [Uploaded legacy configuration and serial evidence summary](reference.md)

Both successful compilation and physical commissioning are required.
