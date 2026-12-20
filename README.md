# LYD Robo3D R1 Plus

Custom Marlin 2.1.3 firmware for the Robo 3D R1 Plus with an Arduino Mega 2560
and RAMPS 1.4 EFB controller. The firmware is a compile-validated development
candidate; physical printer validation is still required.

## Firmware

- [Firmware project and build instructions](firmware/README.md)
- [Build workflow and downloadable artifacts](https://github.com/lydiaperspective/lyd-robo3d-r1-plus/actions/workflows/firmware.yml)
- [Arduino IDE guide](firmware/ARDUINO.md)
- [Stock R1 Plus compatibility audit](firmware/COMPATIBILITY.md)
- [Pre-flash and commissioning checklist](firmware/VALIDATION.md)

Use the current v0.2.1 candidate (do not use historical v0.1 or v0.2 firmware archives).
The maintenance hotfix corrects a headless AVR notification defect; see
[PATCHES.md](firmware/PATCHES.md).
Download **robo-r1plus-arduino-ide-unvalidated** from a successful workflow run
if you intend to use Arduino IDE. You do not need the precompiled HEX
artifact or the separate build logs for this method.

## Desktop setup

### Linux setup using Arduino IDE 2 (Flatpak)

Install the community-maintained Arduino IDE 2 package from Flathub:

```bash
flatpak install flathub cc.arduino.IDE2
```

Before flashing, stop any print, let the printer cool, disconnect it from
OctoPrint and unplug the Raspberry Pi's USB cable. Connect the Mega to your
desktop using a USB data cable. Identify the actual serial device and its group:

```bash
ls -l /dev/ttyACM* /dev/ttyUSB* 2>/dev/null
id -nG
```

The Robo's Arduino Mega normally appears as `/dev/ttyACM0` (the number may
differ). Add your desktop user to the group shown by the device, if needed.
On Arch-based systems this is usually `uucp`:

```bash
sudo usermod -aG uucp "$USER"
```

On Debian, Ubuntu and usually Fedora it is `dialout` instead:

```bash
sudo usermod -aG dialout "$USER"
```

Use only the command matching your device's group. **Log out and log back in**
to activate the new membership, then check `id -nG` again.

Check the Flatpak application's access to devices:

```bash
flatpak info --show-permissions cc.arduino.IDE2
```

If the output already includes `devices=all;`, no additional override is
needed. If device access is missing and the port is not visible in the IDE,
grant device access to this application:

```bash
flatpak override --user --device=all cc.arduino.IDE2
```

This override grants broad hardware access to Arduino IDE; it does not
bypass Linux serial-port permissions. Avoid running the IDE as root or
making the serial devices world-writable. Restart the app after changes:

```bash
flatpak run cc.arduino.IDE2
```

In Boards Manager, install **Arduino AVR Boards 1.8.6**. Extract the
`robo-r1plus-arduino-ide-unvalidated` Actions artifact and open
`Marlin/Marlin.ino`. Select Arduino Mega or Mega 2560, processor ATmega2560,
and the actual serial port. Leave the programmer setting unchanged.
Use **Verify** to compile. Only use **Upload** after completing the
pre-flash backup and hardware validation checklist; do not burn the bootloader.

References: [Flathub Arduino IDE 2 package](https://flathub.org/apps/cc.arduino.IDE2),
[Arduino Linux port access troubleshooting](https://support.arduino.cc/hc/en-us/articles/360016495679-Fix-port-access-on-Linux).

