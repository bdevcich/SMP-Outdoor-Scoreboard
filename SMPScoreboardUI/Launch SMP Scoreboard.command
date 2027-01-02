#!/bin/bash
# Mac launcher: double-click to start the scoreboard.
# Works from wherever this folder is kept.
cd "$(dirname "$0")" || exit 1

if ! python3 -c "import tkinter"; then
    echo
    echo "Python 3 with Tcl/Tk was not found. See the Setup section of README.md."
    read -r -p "Press Return to close."
    exit 1
fi

echo "Scoreboard running. Keep this window open until the game is over."
if ! python3 SMPScoreboardUI.py; then
    echo
    echo "The scoreboard stopped because of the error above."
    read -r -p "Press Return to close."
    exit 1
fi
