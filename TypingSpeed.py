#!/usr/bin/env python3
"""
Lightweight live typing speed reporter.
Writes an instantaneous WPM to ~/.cache/typing_speed.log on each key press and
writes 0 immediately when no keypress is detected within 0.6s.
"""
import os
import sys
import time
from collections import deque
from select import select

try:
    from evdev import InputDevice, list_devices, ecodes
except Exception:
    sys.stderr.write("ERROR: python-evdev required.\n")
    sys.exit(1)

LOG = os.path.expanduser("~/.cache/typing_speed.log")
os.makedirs(os.path.dirname(LOG), exist_ok=True)

def find_keyboards():
    devs = []
    ignore = (
        "mouse",
        "touchpad",
        "trackpad",
        "touchscreen",
        "stylus",
        "pen",
        "joystick",
        "gamepad",
        "gpio",
        "video",
        "power",
        "speaker",
        "hdmi",
        "mc",
    )

    for p in list_devices():
        try:
            d = InputDevice(p)
        except Exception:
            continue
        name = (d.name or "").lower()
        # skip clearly non-keyboard devices
        if any(x in name for x in ignore):
            continue
        caps = d.capabilities().get(ecodes.EV_KEY)
        if not caps:
            continue
        # include device if it has key codes
        devs.append(d)
    # fallback: if nothing identified, try anything with EV_KEY
    if not devs:
        for p in list_devices():
            try:
                d = InputDevice(p)
            except Exception:
                continue
            if d.capabilities().get(ecodes.EV_KEY):
                devs.append(d)
    return devs

devs = find_keyboards()
if not devs:
    sys.stderr.write("No keyboard found.\n")
    sys.exit(2)

# Use all keyboards
fds = {d.fd: d for d in devs}

PRESS_TIMES = deque()
LAST_WRITE = 0
TIMEOUT = 0.6  # seconds to consider typing stopped

def write(val):
    global LAST_WRITE
    s = str(int(val))
    try:
        with open(LOG, 'w', encoding='utf-8') as f:
            f.write(s + "\n")
        LAST_WRITE = time.time()
    except Exception:
        pass

write(0)

try:
    while True:
        # non-blocking read by polling
        r, _, _ = select(list(fds.keys()), [], [], TIMEOUT)
        now = time.time()
        if r:
            # record key presses timestamps
            for fd in r:
                dev = fds.get(fd)
                try:
                    for ev in dev.read():
                        if ev.type == ecodes.EV_KEY and ev.value == 1:
                            PRESS_TIMES.append(ev.timestamp())
                            # compute instantaneous WPM over last 1s
                            cutoff = ev.timestamp() - 1.0
                            while PRESS_TIMES and PRESS_TIMES[0] < cutoff:
                                PRESS_TIMES.popleft()
                            keys = len(PRESS_TIMES)
                            wpm = int((keys / 5.0) * 60.0)
                            write(wpm)
                except BlockingIOError:
                    continue
                except OSError:
                    continue
        else:
            # timeout -> no key pressed recently
            # if last write wasn't zero, write zero immediately
            if time.time() - LAST_WRITE >= 0.0:
                write(0)
except KeyboardInterrupt:
    write(0)
    sys.exit(0)
