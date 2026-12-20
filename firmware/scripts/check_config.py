#!/usr/bin/env python3
"""Check the safety-critical and machine-specific settings before a build.

This is a text-level regression check, not a substitute for Marlin's compiler
sanity checks or hardware validation.
"""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1] / "marlin"


def definitions(path):
    result = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*#define\s+(\w+)(?:\s+(.*))?$", line)
        if match:
            key, value = match.groups()
            result.setdefault(key, []).append((value or "").split("//", 1)[0].strip())
    return result


def check(path, expected, disabled):
    defs = definitions(root / path)
    for key, value in expected.items():
        actual = defs.get(key, [])
        if actual != [value]:
            raise SystemExit(f"{path}: expected {key}={value!r}, got {actual!r}")
    for key in disabled:
        if key in defs:
            raise SystemExit(f"{path}: {key} must remain disabled for this baseline")


check("Configuration.h", {
    "CONFIGURATION_H_VERSION": "02010300",
    "MOTHERBOARD": "BOARD_RAMPS_14_EFB",
    "SERIAL_PORT": "0",
    "BAUDRATE": "250000",
    "EXTRUDERS": "1",
    "TEMP_SENSOR_0": "1",
    "TEMP_SENSOR_BED": "1",
    "HEATER_0_MAXTEMP": "275",
    "BED_MAXTEMP": "110",
    "PREHEAT_1_TEMP_BED": "60",
    "PREHEAT_2_TEMP_BED": "100",
    "THERMAL_PROTECTION_HOTENDS": "",
    "THERMAL_PROTECTION_BED": "",
    "PREVENT_COLD_EXTRUSION": "",
    "ENDSTOPPULLUPS": "",
    "X_MIN_ENDSTOP_HIT_STATE": "HIGH",
    "Y_MIN_ENDSTOP_HIT_STATE": "HIGH",
    "Z_MIN_ENDSTOP_HIT_STATE": "LOW",
    "Z_MIN_PROBE_ENDSTOP_HIT_STATE": "LOW",
    "Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN": "",
    "FIX_MOUNTED_PROBE": "",
    "Z_SAFE_HOMING": "",
    "VALIDATE_HOMING_ENDSTOPS": "",
    "DETECT_BROKEN_ENDSTOP": "",
    "NOZZLE_TO_PROBE_OFFSET": "{ 0, 0, 1 }",
    "X_BED_SIZE": "220", "Y_BED_SIZE": "220", "Z_MAX_POS": "200",
    "Z_MIN_POS": "0",
    "DEFAULT_AXIS_STEPS_PER_UNIT": "{ 80, 80, 800, 723.38 }",
    "DEFAULT_MAX_FEEDRATE": "{ 150, 150, 5, 25 }",
    "DEFAULT_MAX_ACCELERATION": "{ 1000, 1000, 100, 3000 }",
    "AUTO_BED_LEVELING_BILINEAR": "",
    "EEPROM_SETTINGS": "",
    "HOST_KEEPALIVE_FEATURE": "",
    "MIN_SOFTWARE_ENDSTOPS": "",
    "MAX_SOFTWARE_ENDSTOPS": "",
}, ["DISABLE_Z", "AUTO_BED_LEVELING_LINEAR", "AUTO_BED_LEVELING_UBL", "NOZZLE_AS_PROBE", "SDSUPPORT"])
check("Configuration_adv.h", {
    "CONFIGURATION_ADV_H_VERSION": "02010300",
    "USE_WATCHDOG": "",
    "EMERGENCY_PARSER": "",
    "G29_RETRY_AND_RECOVER": "",
    "G29_MAX_RETRIES": "0",
    "G29_HALT_ON_FAILURE": "",
    "ADVANCED_OK": "",
    "BUFSIZE": "4",
    "MAX_CMD_SIZE": "96",
    "RX_BUFFER_SIZE": "128",
    "TX_BUFFER_SIZE": "64",
    "AUTO_REPORT_TEMPERATURES": "",
}, ["LIN_ADVANCE", "FT_MOTION", "INPUT_SHAPING_X", "INPUT_SHAPING_Y", "INPUT_SHAPING_Z", "SERIAL_XON_XOFF", "G29_SUCCESS_COMMANDS", "G29_RECOVER_COMMANDS", "G29_FAILURE_COMMANDS"])
print("Robo R1+ static configuration checks passed.")
