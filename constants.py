"""Linux input event codes used by joyfilter.

Only the codes we actually need are exposed here; everything else in
evdev.ecodes is deliberately ignored.
"""

from evdev import ecodes as e

# --- Physical (DragonRise) button codes --------------------------------
BTN_TOP      = e.BTN_TOP
BTN_TRIGGER  = e.BTN_TRIGGER
BTN_JOYSTICK = e.BTN_JOYSTICK
BTN_THUMB2   = e.BTN_THUMB2
BTN_THUMB    = e.BTN_THUMB
BTN_BASE4    = e.BTN_BASE4

ABS_HAT0X = e.ABS_HAT0X
ABS_HAT0Y = e.ABS_HAT0Y

# --- Virtual (output) codes ---------------------------------------------
BTN_NORTH = e.BTN_NORTH   # X
BTN_WEST  = e.BTN_WEST    # Y
BTN_SOUTH = e.BTN_SOUTH   # A
BTN_EAST  = e.BTN_EAST    # B
BTN_START = e.BTN_START

# --- Event types ----------------------------------------------------------
EV_KEY = e.EV_KEY
EV_ABS = e.EV_ABS
EV_SYN = e.EV_SYN
