# LYD Marlin v0.2.1 maintenance hotfix

## Headless AVR host notification fix

Observed on a physical stock Robo R1 Plus after G29: all nine samples
completed, the EEPROM save reported success, then OctoPrint received a
long corrupted `//action:notification` payload. Subsequent position reports
and temperature responses were valid.

At the pinned Marlin 2.1.3 commit, the `!HAS_STATUS_MESSAGE` implementations
of `MarlinUI::_set_status` and `MarlinUI::_set_alert` ignore the `pgm` flag
and always call the RAM-string notification function. On the ATmega2560
a message from program memory must be read using the corresponding
program-memory function. The settings-save call passes a flash string,
so this is a concrete source-level explanation for the observed output.

`patches/0001-headless-host-notification-flash-strings.patch` makes those
two handlers use the same RAM/flash dispatch already used by the adjacent
headless status-and-level handler. It is applied to both the PlatformIO
source checkout and the independently exported Arduino IDE sketch, with
exact pre/post source hashes checked.

The host-side regression test compiles the two actual extracted methods
with stub RAM and flash handlers and checks both paths. The unpatched
source fails; the corrected source passes. This test does not simulate
AVR memory or a full firmware runtime. The workflow must also complete
both AVR builds and the owner must retest G29 / M500 notifications on the
printer. The underlying cause of the original long-print stall is still
unconfirmed.

**No printer configuration, motion geometry, thermal limits, sensor type,
probe polarity, EEPROM format or calibration defaults have been changed.**
The v0.2 compatibility audit and slicer/OctoPrint profiles still apply.
Use a successful v0.2.1 workflow artifact, not a previously downloaded
v0.2 or v0.1 firmware ZIP. Follow the commissioning checklist; never print
unattended until verification is complete.

The patch is based on the repository's pinned upstream revision
`1f3bcf236341b088251353026ab3757dd101e4d4`. The upstream code and license
remain included in the source export.
