# joyfilter

Reads your DragonRise USB controller via `evdev`, remaps it to a minimal
9-input virtual gamepad (A, B, X, Y, Start, D-Pad Up/Down/Left/Right), and
exposes that virtual gamepad through the kernel's `uinput` interface so it
shows up as a normal joystick device — which Cemu (via SDL) can then see
and let you bind in its controller settings.

```
DragonRise USB Controller → evdev → mapper.py → uinput virtual device → Cemu (SDL)
```

## Files

| File | Purpose |
|---|---|
| `joyfilter.py` | Main program: finds the pad, opens it, runs the event loop |
| `mapper.py` | The button/hat translation table |
| `virtual.py` | Wraps `evdev.UInput` to create + drive the virtual pad |
| `constants.py` | Linux input event codes used by the project |
| `requirements.txt` | Python dependency (just `evdev`) |
| `99-joyfilter-uinput.rules` | udev rule so your user can write to `/dev/uinput` |
| `joyfilter.service` | Optional systemd user service to auto-start joyfilter |

## 1. Install dependencies (CachyOS / Arch)

```bash
sudo pacman -S python python-pip
pip install --user -r requirements.txt
```

(`python-evdev` is also packaged as `python-evdev` on the AUR if you'd
rather use pacman: `yay -S python-evdev`.)

## 2. Grant permissions

You need two things: read access to your controller's `/dev/input/eventN`
node, and write access to `/dev/uinput`. Both are covered by being in the
`input` group.

```bash
sudo cp 99-joyfilter-uinput.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger

sudo usermod -aG input $USER
```

**Log out and back in** (or reboot) so the group change takes effect.

## 3. Find your controller

Plug in the DragonRise pad, then run:

```bash
python3 -c "from evdev import InputDevice, list_devices; [print(p, InputDevice(p).name) for p in list_devices()]"
```

You should see a line like:

```
/dev/input/event5 DragonRise Inc.   Generic   USB  Joystick
```

joyfilter auto-detects any device whose name contains "dragonrise", so
you normally won't need to hardcode the path. If auto-detection ever
fails (e.g. a differently-named clone chipset), pass the path manually:

```bash
python3 joyfilter.py /dev/input/event5
```

## 4. Run it

```bash
cd joyfilter
python3 joyfilter.py
```

You should see something like:

```
Physical controller: /dev/input/event5 (DragonRise Inc.   Generic   USB  Joystick)
Virtual controller created: 'JoyFilter Virtual Controller' -> /dev/input/eventNN
Grabbed physical device (exclusive access).
Listening for events. Press Ctrl+C to stop.
```

By default joyfilter **grabs** the physical device exclusively, so only
the virtual pad is visible to other programs (including Cemu) — this
avoids double input if Cemu also happens to enumerate the raw DragonRise
device. If you want Cemu to still see the raw device too (e.g. for
debugging), set `GRAB_PHYSICAL = False` at the top of `joyfilter.py`.

Leave this running in a terminal (or start it as a systemd service, see
below) while you use Cemu.

## 5. Configure Cemu

1. Open Cemu → **Options → Input settings** (or the controller icon).
2. Add/select a controller slot, set **Controller API** to **SDL**.
3. In the device dropdown you should now see **"JoyFilter Virtual
   Controller"** — select it.
4. Click each button in Cemu's mapping UI (A, B, X, Y, Start, D-Pad) and
   press the corresponding button on your physical DragonRise pad —
   joyfilter will have already translated it, so Cemu just needs to
   record whatever comes through on the virtual device.
5. Save the profile.

Cemu talks to controllers through SDL, and SDL only needs the device to
declare gamepad-range button codes and a hat axis to recognize it as a
joystick — no `SDL_GameControllerDB` entry is required for Cemu's manual
per-button mapping screen to work.

## 6. (Optional) Auto-start with systemd

```bash
mkdir -p ~/.config/systemd/user
cp joyfilter.py mapper.py virtual.py constants.py ~/joyfilter/   # adjust path as needed
cp joyfilter.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now joyfilter.service
```

Check status/logs with:

```bash
systemctl --user status joyfilter.service
journalctl --user -u joyfilter.service -f
```

## Troubleshooting

- **`PermissionError: [Errno 13] Permission denied: '/dev/uinput'`**
  The udev rule wasn't applied or you haven't re-logged-in after joining
  the `input` group. Re-check step 2, and confirm with `groups` that
  `input` is listed.

- **joyfilter can't find the DragonRise pad**
  Run the device-listing one-liner from step 3 and pass the path
  explicitly: `python3 joyfilter.py /dev/input/eventN`.

- **Cemu doesn't list "JoyFilter Virtual Controller"**
  Make sure joyfilter is still running (it must stay open the whole
  time Cemu is used), and that Cemu's Controller API is set to **SDL**
  (not DirectInput/XInput, which are Windows-only backends).

- **Buttons work but D-Pad doesn't (or vice versa)**
  Confirm your pad reports `ABS_HAT0X`/`ABS_HAT0Y` for the D-Pad, not
  `BTN_DPAD_*` — run `evtest` (`sudo pacman -S evtest`) against your raw
  device and watch which event codes fire when you press D-Pad
  directions; adjust `mapper.py`'s `HAT_MAP` if your unit differs.
