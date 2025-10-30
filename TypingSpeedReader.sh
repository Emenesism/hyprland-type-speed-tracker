#!/usr/bin/env bash
# Reader script for Waybar custom module. Starts TypingSpeed.py (if not running)
# and prints the latest value to stdout.

SCRIPT_DIR="$HOME/.config/hypr/scripts"
DAEMON="$SCRIPT_DIR/TypingSpeed.py"
LOGFILE="$HOME/.cache/typing_speed.log"

# start daemon if not running
if ! pgrep -f "TypingSpeed.py" >/dev/null 2>&1; then
    nohup "$DAEMON" >/dev/null 2>&1 &
    sleep 0.5
fi

# print the latest value (single line for Waybar)
if [ -f "$LOGFILE" ]; then
    tail -n1 "$LOGFILE" 2>/dev/null | tr -d '\r'
else
    echo 0
fi
