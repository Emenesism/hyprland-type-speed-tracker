#!/usr/bin/env python3
import time
from evdev import InputDevice, categorize, ecodes, list_devices
import sys

def find_keyboard():
    for path in list_devices():
        dev = InputDevice(path)
        if 'keyboard' in dev.name.lower():
            return dev
    return None

def main():
    dev = find_keyboard()
    if not dev:
        print("No keyboard device found.")
        sys.exit(1)
    wpm = 0
    chars = 0
    start = time.time()
    last = start
    for event in dev.read_loop():
        if event.type == ecodes.EV_KEY and event.value == 1:
            chars += 1
        now = time.time()
        if now - last >= 1:
            wpm = int((chars / 5) * 60 / (now - start))
            print(wpm)
            sys.stdout.flush()
            last = now
            chars = 0
            start = now

if __name__ == "__main__":
    main()
