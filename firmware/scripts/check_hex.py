#!/usr/bin/env python3
"""Check an Intel HEX firmware image for corruption and bootloader overlap."""
from pathlib import Path
import sys


def validate(path):
    # ATmega2560: 256 KiB total, reserve the Arduino Mega's 8 KiB boot section.
    app_limit = 0x3E000
    base = 0
    data_bytes = 0
    eof = False
    for lineno, line in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        if eof or not line.startswith(":"):
            raise ValueError(f"line {lineno}: invalid record or data after EOF")
        try:
            record = bytes.fromhex(line[1:])
        except ValueError as exc:
            raise ValueError(f"line {lineno}: invalid hex") from exc
        if len(record) < 5 or len(record) != record[0] + 5 or sum(record) % 256:
            raise ValueError(f"line {lineno}: bad record length/checksum")
        n = record[0]
        offset = int.from_bytes(record[1:3], "big")
        kind = record[3]
        payload = record[4:-1]
        if kind == 0:
            if base + offset + n > app_limit:
                raise ValueError(f"line {lineno}: data overlaps reserved bootloader flash")
            data_bytes += n
        elif kind == 1:
            if n or offset:
                raise ValueError(f"line {lineno}: bad EOF")
            eof = True
        elif kind in (2, 4):
            if n != 2 or offset:
                raise ValueError(f"line {lineno}: bad extended address")
            base = int.from_bytes(payload, "big") << (4 if kind == 2 else 16)
        elif kind in (3, 5):
            if n != 4 or offset:
                raise ValueError(f"line {lineno}: bad start address")
        else:
            raise ValueError(f"line {lineno}: unsupported record type {kind}")
    if not eof or not data_bytes:
        raise ValueError("Missing EOF or empty image")
    return data_bytes


if __name__ == "__main__":
    print(f"Intel HEX validation passed: {validate(Path(sys.argv[1]))} data bytes")
