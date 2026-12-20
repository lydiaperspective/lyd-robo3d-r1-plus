#!/usr/bin/env python3
"""Check the effective AVR preprocessor configuration, including resolved RAMPS
pins and Marlin conditional features, not just the editable headers.
Requires the PlatformIO compilation database (target compiledb).
Does not test a physical controller or printer.
"""
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

source = Path(sys.argv[1]).resolve()
entries = json.loads((source / "compile_commands.json").read_text())
entry = next(e for e in entries if Path(e["file"]).name == "Warnings.cpp")
args = entry.get("arguments") or shlex.split(entry["command"])
output_arg = args.index("-o")
del args[output_arg:output_arg + 2]
args.remove("-c")
result = subprocess.run(args + ["-dM", "-E"], cwd=entry["directory"],
                        check=True, capture_output=True, text=True)
macros = dict(re.findall(r"^#define (\w+)(?:[ \t]+(.*))?$", result.stdout, re.M))


def resolve(name):
    seen = set()
    value = macros.get(name)
    while value in macros and value not in seen:
        seen.add(value)
        value = macros[value]
    return value


def require(name, expected):
    actual = resolve(name)
    # Pin numbers and Arduino HIGH/LOW may be emitted in hex or decimal.
    if isinstance(expected, int):
        try:
            actual = int(actual, 0)
        except (TypeError, ValueError):
            pass
    if actual != expected:
        raise SystemExit(f"Effective configuration: {name}: expected {expected!r}, got {actual!r}")


# RAMPS 1.4 EFB: digital step/direction/enable, min switches and MOSFETs.
for axis, pins in {"X": (54, 55, 38), "Y": (60, 61, 56),
                   "Z": (46, 48, 62), "E0": (26, 28, 24)}.items():
    for kind, pin in zip(("STEP", "DIR", "ENABLE"), pins):
        require(f"{axis}_{kind}_PIN", pin)
    require(f"{axis}_DRIVER_TYPE", "A4988")
for name, expected in {
    "HEATER_0_PIN": 10, "HEATER_BED_PIN": 8, "FAN0_PIN": 9,
    "TEMP_0_PIN": 13, "TEMP_BED_PIN": 14,  # Analog channels, not digital pins
    "X_MIN_PIN": 3, "Y_MIN_PIN": 14, "Z_MIN_PIN": 18,
    "X_MIN_ENDSTOP_HIT_STATE": 1, "Y_MIN_ENDSTOP_HIT_STATE": 1,
    "Z_MIN_ENDSTOP_HIT_STATE": 0, "Z_MIN_PROBE_ENDSTOP_HIT_STATE": 0,
    "USE_X_MIN": 1, "USE_Y_MIN": 1, "USE_Z_MIN": 1,
    "HOMING_Z_WITH_PROBE": 1, "NUM_Z_STEPPERS": 1, "NUM_SERVOS": 0,
    "FAN_COUNT": 1, "EXTRUDERS": 1, "TEMP_SENSOR_0": 1,
    "TEMP_SENSOR_BED": 1, "HAS_HEATED_BED": 1, "HAS_HOTEND": 1,
    "X_ENABLE_ON": 0, "Y_ENABLE_ON": 0, "Z_ENABLE_ON": 0, "E_ENABLE_ON": 0,
    "INVERT_X_DIR": "true", "INVERT_Y_DIR": "false",
    "INVERT_Z_DIR": "true", "INVERT_E0_DIR": "false",
    "X_HOME_DIR": -1, "Y_HOME_DIR": -1, "Z_HOME_DIR": -1,
    "BAUDRATE": 250000, "SERIAL_PORT": 0, "GRID_MAX_POINTS_X": 3,
    "GRID_MAX_POINTS_Y": 3, "HEATER_0_MAXTEMP": 275, "HOTEND_OVERSHOOT": 15,
    "BED_MAXTEMP": 110, "BED_OVERSHOOT": 10,
    "G29_MAX_RETRIES": 0, "Z_PROBE_LOW_POINT": -2,
}.items():
    require(name, expected)

for name in (
    "ENDSTOPPULLUP_XMIN", "ENDSTOPPULLUP_YMIN", "ENDSTOPPULLUP_ZMIN",
    "Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN", "FIX_MOUNTED_PROBE", "Z_SAFE_HOMING",
    "VALIDATE_HOMING_ENDSTOPS", "DETECT_BROKEN_ENDSTOP", "AUTO_BED_LEVELING_BILINEAR",
    "G29_RETRY_AND_RECOVER", "G29_HALT_ON_FAILURE",
    "THERMAL_PROTECTION_BED", "THERMAL_PROTECTION_HOTENDS",
    "PREVENT_COLD_EXTRUSION", "USE_WATCHDOG", "EMERGENCY_PARSER",
    "EEPROM_SETTINGS", "MIN_SOFTWARE_ENDSTOPS", "MAX_SOFTWARE_ENDSTOPS",
):
    if name not in macros:
        raise SystemExit(f"Effective configuration: required {name} is absent")

for name in (
    "USE_Z_MIN_PROBE", "USE_X_MAX", "USE_Y_MAX", "USE_Z_MAX",
    "HAS_MEDIA", "HAS_WIRED_LCD", "HAS_MARLINUI_MENU", "HAS_TRINAMIC_CONFIG",
    "HAS_FILAMENT_SENSOR", "FILAMENT_RUNOUT_SENSOR", "FILAMENT_WIDTH_SENSOR",
    "HAS_FILWIDTH_ADC", "PSU_CONTROL", "POWER_LOSS_RECOVERY", "HAS_AUTO_FAN",
    "USE_CONTROLLER_FAN", "BLTOUCH", "Z_MULTI_ENDSTOPS", "Z_STEPPER_AUTO_ALIGN",
    "SENSORLESS_HOMING", "LIN_ADVANCE", "FT_MOTION", "INPUT_SHAPING_X",
    "INPUT_SHAPING_Y", "INPUT_SHAPING_Z", "LASER_FEATURE", "SPINDLE_FEATURE",
    "MMU_MODEL", "G29_SUCCESS_COMMANDS", "G29_RECOVER_COMMANDS",
    "G29_FAILURE_COMMANDS",
):
    if name in macros:
        raise SystemExit(f"Effective configuration: unexpected feature {name}")

print("Effective AVR configuration passed: RAMPS EFB pins, stock A4988 motors,")
print("shared Z-min probe, two type-1 thermistors, one fan, conservative heater")
print("limits, homing/probing safeguards and headless feature exclusions.")
