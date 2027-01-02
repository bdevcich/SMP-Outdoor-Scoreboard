#!/bin/bash
# Mac only. Run once to put an "SMP Scoreboard" icon on the desktop.
# Run it again if this folder moves or Python is reinstalled.

REPO="$(cd "$(dirname "$0")" && pwd)" || exit 1
APP="$HOME/Desktop/SMP Scoreboard.app"

find_python() {
    local candidate
    for candidate in \
        "$SCOREBOARD_PYTHON" \
        /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
        "$(command -v python3)" \
        /usr/local/bin/python3 \
        /opt/homebrew/bin/python3
    do
        # Apple's own Python can come with Tk 8.5, which shows blank windows.
        if [ -x "$candidate" ] && "$candidate" -c \
            "import sys, tkinter; sys.exit(tkinter.TkVersion < 8.6)" 2>/dev/null
        then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

if ! PYTHON="$(find_python)"; then
    echo "Could not find Python 3 with Tcl/Tk 8.6 or newer."
    echo "See the Setup section of README.md, then run this again."
    exit 1
fi

# Build in a temporary folder, so a failure never leaves half an app behind.
BUILD="$(mktemp -d "${TMPDIR:-/tmp}/smp-icon.XXXXXX")" || exit 1
trap 'rm -rf "$BUILD"' EXIT
CONTENTS="$BUILD/SMP Scoreboard.app/Contents"
mkdir -p "$CONTENTS/MacOS" "$CONTENTS/Resources" || exit 1

cat > "$CONTENTS/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key><string>scoreboard</string>
    <key>CFBundleIdentifier</key><string>local.smp.scoreboard</string>
    <key>CFBundleName</key><string>SMP Scoreboard</string>
    <key>CFBundleIconFile</key><string>scoreboard</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>LSUIElement</key><true/>
</dict>
</plist>
PLIST

START="$CONTENTS/MacOS/scoreboard"
{
    echo '#!/bin/bash'
    echo '# Made by "Install Desktop Icon.command". Run that again instead of editing this.'
    printf 'REPO=%q\n' "$REPO"
    printf 'PYTHON=%q\n' "$PYTHON"
    cat <<'SCRIPT'
LOG="$HOME/Library/Logs/SMP Scoreboard.log"
MOVED='The scoreboard folder has moved or been deleted. Open the folder and run "Install Desktop Icon" again.'

popup() {
    osascript \
        -e 'on run argv' \
        -e 'display dialog (item 1 of argv) with title "SMP Scoreboard" buttons {"OK"} default button 1' \
        -e 'end run' \
        "$1" >/dev/null
}

if [ ! -f "$REPO/SMPScoreboardUI.py" ]; then
    popup "$MOVED"
    exit 1
fi

if ! "$PYTHON" -c "import tkinter" 2>/dev/null; then
    popup 'Python could not be started. Open the scoreboard folder and run "Install Desktop Icon" again.'
    exit 1
fi

# Two copies would compete for the scoreboard, however each was started.
if pgrep -u "$(id -u)" -f '[Pp]ython[^ ]* (.*[/ ])?SMPScoreboardUI[^/ ]*\.py' >/dev/null; then
    popup "The scoreboard is already open."
    exit 0
fi

if ! cd "$REPO"; then
    popup "$MOVED"
    exit 1
fi
mkdir -p "$(dirname "$LOG")"

# Leave the program running and finish. While this script runs, macOS thinks the
# app is open and ignores more clicks, so "already open" would never be shown.
# set -m gives the program its own process group, so it isn't stopped with this.
set -m
(
    if ! "$PYTHON" SMPScoreboardUI.py >"$LOG" 2>&1; then
        popup "The scoreboard stopped because of a problem. Details are in $LOG"
    fi
) </dev/null >/dev/null 2>&1 &
exit 0
SCRIPT
} > "$START" || exit 1
chmod +x "$START"

make_icon() {
    local set="$BUILD/scoreboard.iconset" source="$REPO/scoreboard_icon.png"
    mkdir "$set" &&
        sips -z 16 16 "$source" --out "$set/icon_16x16.png" &&
        sips -z 32 32 "$source" --out "$set/icon_32x32.png" &&
        sips -z 64 64 "$source" --out "$set/icon_32x32@2x.png" &&
        sips -z 128 128 "$source" --out "$set/icon_128x128.png" &&
        iconutil -c icns -o "$CONTENTS/Resources/scoreboard.icns" "$set"
}
if ! make_icon >/dev/null 2>&1; then
    echo "Note: the scoreboard picture could not be added, so it will have a plain icon."
fi

mkdir -p "$HOME/Desktop"
if ! { rm -rf "$APP" && mv "$BUILD/SMP Scoreboard.app" "$APP"; }; then
    echo "Could not put the icon on the desktop. See the error above."
    exit 1
fi

case "$REPO/" in
    "$HOME/Desktop/"* | "$HOME/Documents/"* | "$HOME/Downloads/"*)
        echo "Note: macOS may block the icon from using this folder:"
        echo "  $REPO"
        echo "If so, move the folder to your home folder ($HOME) and run this again."
        ;;
esac

echo "Done. Double-click SMP Scoreboard on the desktop to start the scoreboard."
