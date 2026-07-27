"""Creates and drives the virtual controller that Cemu/SDL will see.

The device only exposes 4 face buttons, Start, and a D-Pad (two hat axes).
Its button codes fall in the kernel's BTN_GAMEPAD range, which is what
causes the kernel's joydev driver (and therefore SDL) to recognize it as
a joystick/gamepad rather than a generic input device.
"""

from evdev import UInput, AbsInfo
from constants import (
    EV_KEY, EV_ABS,
    BTN_NORTH, BTN_WEST, BTN_SOUTH, BTN_EAST, BTN_START,
    ABS_HAT0X, ABS_HAT0Y,
)

DEVICE_NAME = "JoyFilter Virtual Controller"


class VirtualController:
    def __init__(self):
        self.device = None

    def create(self):
        capabilities = {
            EV_KEY: [BTN_SOUTH, BTN_EAST, BTN_WEST, BTN_NORTH, BTN_START],
            EV_ABS: [
                (ABS_HAT0X, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
                (ABS_HAT0Y, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
            ],
        }
        self.device = UInput(
            events=capabilities,
            name=DEVICE_NAME,
            vendor=0x1209,   # generic/test vendor id (pid.codes)
            product=0x0001,
            version=0x0100,
        )
        return self.device

    def emit_button(self, code, value):
        self.device.write(EV_KEY, code, value)

    def emit_hat(self, code, value):
        self.device.write(EV_ABS, code, value)

    def sync(self):
        self.device.syn()

    def close(self):
        if self.device:
            self.device.close()
