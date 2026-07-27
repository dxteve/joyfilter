#!/usr/bin/env python3
"""joyfilter - remaps a DragonRise USB controller onto a minimal virtual
gamepad (A/B/X/Y/Start + D-Pad) for use with Cemu on Linux.

Usage:
    python3 joyfilter.py [/dev/input/eventN]

If no device path is given, joyfilter auto-detects the first connected
device whose name contains "dragonrise" (case-insensitive).
"""

import sys

from evdev import InputDevice, list_devices

from constants import EV_KEY, EV_ABS
from mapper import map_button, map_hat
from virtual import VirtualController

PHYSICAL_NAME_HINT = "dragonrise"
GRAB_PHYSICAL = True  # exclusive access: stops Cemu/SDL from also seeing the raw pad


def find_physical_device():
    """Locate the DragonRise controller among /dev/input/event* devices."""
    for path in list_devices():
        dev = InputDevice(path)
        if PHYSICAL_NAME_HINT in dev.name.lower():
            return dev
    return None


def main():
    if len(sys.argv) > 1:
        phys = InputDevice(sys.argv[1])
    else:
        phys = find_physical_device()

    if phys is None:
        print("Could not find a DragonRise controller under /dev/input/event*.")
        print("Available devices:")
        for path in list_devices():
            d = InputDevice(path)
            print(f"  {path}: {d.name}")
        print("\nYou can also run: python3 joyfilter.py /dev/input/eventN")
        sys.exit(1)

    print(f"Physical controller: {phys.path} ({phys.name})")

    virt = VirtualController()
    virt.create()
    print(f"Virtual controller created: '{virt.device.name}' -> {virt.device.device}")

    if GRAB_PHYSICAL:
        try:
            phys.grab()
            print("Grabbed physical device (exclusive access).")
        except OSError as exc:
            print(f"Warning: could not grab physical device ({exc}); continuing without it.")

    print("Listening for events. Press Ctrl+C to stop.")
    try:
        for event in phys.read_loop():
            if event.type == EV_KEY:
                vcode = map_button(event.code)
                if vcode is None:
                    continue
                virt.emit_button(vcode, event.value)
                virt.sync()

            elif event.type == EV_ABS:
                vcode = map_hat(event.code)
                if vcode is None:
                    continue
                virt.emit_hat(vcode, event.value)
                virt.sync()

    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        if GRAB_PHYSICAL:
            try:
                phys.ungrab()
            except OSError:
                pass
        virt.close()


if __name__ == "__main__":
    main()
