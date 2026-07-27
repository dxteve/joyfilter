"""Translates physical DragonRise evdev events into virtual-controller events.

Mapping (from buttons.txt):
    BTN_TOP                  -> X      -> BTN_NORTH
    BTN_JOYSTICK/BTN_TRIGGER -> Y      -> BTN_WEST
    BTN_THUMB2                -> A      -> BTN_SOUTH
    BTN_THUMB                 -> B      -> BTN_EAST
    BTN_BASE4                 -> Start  -> BTN_START
    ABS_HAT0X / ABS_HAT0Y      -> D-Pad -> passthrough
"""

from constants import (
    BTN_TOP, BTN_TRIGGER, BTN_JOYSTICK, BTN_THUMB2, BTN_THUMB, BTN_BASE4,
    BTN_NORTH, BTN_WEST, BTN_SOUTH, BTN_EAST, BTN_START,
    ABS_HAT0X, ABS_HAT0Y,
)

# Physical button code -> virtual button code
BUTTON_MAP = {
    BTN_TOP:      BTN_NORTH,  # X
    BTN_JOYSTICK: BTN_WEST,   # Y
    BTN_TRIGGER:  BTN_WEST,   # Y (some DragonRise units report this code instead)
    BTN_THUMB2:   BTN_SOUTH,  # A
    BTN_THUMB:    BTN_EAST,   # B
    BTN_BASE4:    BTN_START,  # Start
}

# Physical hat axis code -> virtual hat axis code (1:1 passthrough)
HAT_MAP = {
    ABS_HAT0X: ABS_HAT0X,
    ABS_HAT0Y: ABS_HAT0Y,
}


def map_button(code):
    """Return the virtual BTN_* code for a physical button code, or None if unmapped."""
    return BUTTON_MAP.get(code)


def map_hat(code):
    """Return the virtual ABS_HAT0* code for a physical hat code, or None if unmapped."""
    return HAT_MAP.get(code)
