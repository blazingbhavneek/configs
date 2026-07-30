#!/usr/bin/env bash
# Toggle the top bar of whichever supported shell is currently running.
# Bound to SUPER+B in hyprland.lua.
if pgrep -f "qs -c caelestia" >/dev/null 2>&1; then
    caelestia shell drawers toggle bar
elif pgrep -f "quickshell/dms" >/dev/null 2>&1; then
    dms ipc call bar toggle
elif pgrep -x noctalia >/dev/null 2>&1; then
    noctalia msg bar-toggle
fi
