# v0.1 development build — superseded

**Historical artifact only. Do not flash this build.** Use a successful CI artifact from the v0.2 audited configuration described in [COMPATIBILITY.md](../../COMPATIBILITY.md).

Compiled on 2026-12-20 from the source configuration committed in
`eb7d382469c9ee87e15261164ed8119115863aec`, using `firmware/build.sh`.

| Component | Version |
| --- | --- |
| Marlin | 2.1.3 |
| Source revision | `1f3bcf236341b088251353026ab3757dd101e4d4` |
| Build environment | mega2560 |
| PlatformIO Core | 6.1.18 |
| Atmel AVR platform | 4.0.1 |
| AVR GCC package | 1.70300.191015 (GCC 7.3.0) |
| Arduino AVR framework | 5.1.0 |
| SCons | 4.40801.0 |

## Verification results

- Static configuration regression checks: PASS.
- PlatformIO build and Marlin compiler sanity checks: PASS.
- Intel HEX record checksums, EOF and application address boundary: PASS.
- Linked application flash: 83,194 / 253,952 bytes (32.8%).
- Static SRAM: 3,000 / 8,192 bytes (36.6%); 5,192 bytes remaining before runtime stack and dynamic allocations.
- ELF sections: .text 82,966 bytes; .data 228 bytes; .bss 2,771 bytes; .noinit 1 byte.
- No compiler diagnostic was observed in the build log; one package mirror
  initially returned HTTP 403, and PlatformIO successfully used another mirror.

`SHA256SUMS` verifies the adjacent HEX. `config-sha256.txt` verifies the two
headers relative to the firmware directory; they match the committed source.
The upstream firmware and build procedure are documented in `../../README.md`.

**This image is a compiled candidate, not an approved production release.**
No physical hardware, thermal, homing, probe, EEPROM migration or long print
tests have been performed. Complete `../../VALIDATION.md` before flashing.
