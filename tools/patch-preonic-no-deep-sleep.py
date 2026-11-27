#!/usr/bin/env python3
"""Preonic workaround: disable the inactivity deep-sleep path that can fail to wake.

Keep LED idle handling, USB/BLE switching, and the battery voltage cutoff.
The CPU stays awake while idle, so battery consumption will be higher until
the deep-sleep wake path is repaired and verified on hardware.
"""
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "lib" / "Kaleidoscope"
target = root / "plugins/Kaleidoscope-Hardware-Keyboardio-Preonic/src/kaleidoscope/device/keyboardio/Preonic.h"
source = target.read_text(encoding="utf-8")
before = (
    "    if (shouldEnterDeepSleep()) {\n"
    "      // Check if we should enter deep sleep\n"
    "      // Only enter deep sleep if no keys are pressed and we're not connected via USB\n"
    "      enterDeepSleep();\n"
    "    }\n"
)
after = (
    "#if 0  // WORKAROUND: disable inactivity deep sleep until wake is reliable\n"
    + before
    + "#endif  // WORKAROUND: restore only after hardware wake verification\n"
)
legacy_after = (
    "#if 0  // DIAGNOSTIC: disable automatic deep sleep only (increased battery drain)\n"
    + before
    + "#endif  // DIAGNOSTIC: restore this block after isolation test\n"
)
if source.count(after) == 1:
    print("Preonic inactivity deep sleep already disabled; battery cutoff unchanged")
elif source.count(legacy_after) == 1:
    target.write_text(source.replace(legacy_after, after, 1), encoding="utf-8")
    print("Updated Preonic deep-sleep workaround; battery cutoff unchanged")
else:
    matches = source.count(before)
    if matches != 1:
        raise SystemExit(f"Preonic deep-sleep call site changed: expected one match, found {matches}")
    target.write_text(source.replace(before, after, 1), encoding="utf-8")
    print("Preonic inactivity deep sleep disabled; battery cutoff unchanged")
