# Desktop icon for the rink MacBook: design

Status: approved 2027-01-02

## Why

Anyone working a game should be able to start the scoreboard by double-clicking an
icon, without PyCharm, folders or Terminal. This is step 1 of 2. Step 2, standalone
Mac and Windows apps in case the laptop dies, gets its own design and will reuse
the icon from this step.

## Goals

- A "SMP Scoreboard" icon on the desktop that starts the program with one double-click
- No Terminal window that could be closed mid-game
- A readable message if it can't start
- `git pull` and edits to `clock_config.ini` take effect without redoing the setup

## Not included

- Running without Python, or on other computers (step 2)
- Any change to the scoreboard program itself
- An icon for the 2024 fallback version

## Approaches

1. **Desktop icon that starts the existing program** (picked as the first step).
   Simple, but needs Python on the laptop.
2. **Standalone apps** (picked as the second step). Work on a spare laptop, but take
   more building and testing.
3. **Rewrite in Go.** Rejected: replaces a working program with an untried one.

## Design

- **`Install Desktop Icon.command`**, in the top folder. Run once on the laptop. It
  finds a Python 3 that has Tcl/Tk, then creates `SMP Scoreboard.app` on the desktop.
  Running it again replaces the icon.
- **The app** is a small folder holding the icon and a start script. The script
  contains the full paths to Python and to this folder, because apps opened from the
  desktop don't get Terminal's settings. It starts the program from this folder, so
  clock times and saved games stay where they are now.
- **Problems** show a pop-up. If the folder was moved or Python is gone, it says to
  run the installer again. If the program fails, it gives the location of a log file,
  `~/Library/Logs/SMP Scoreboard.log`.
- **The icon** is the existing `scoreboard_icon.png`, unchanged. At 64x64 it suits the
  Air's normal desktop icon size; it may look soft if enlarged or on a Retina screen.
- `Launch SMP Scoreboard.command` stays as a backup.
- The README and operator guide make the desktop icon the normal way to start.

## Testing

Automated tests cover the installer's output, folder names with spaces, and the
failure messages, using stand-ins for the Mac-only parts. These need checking by hand
on the MacBook:

1. The installer runs, and the icon looks right.
2. Double-clicking opens the scoreboard with no Terminal window.
3. Double-clicking again while it runs doesn't open a second copy, since two would
   compete for the scoreboard.
4. Save, close, reopen and Load brings the game back.
5. It connects to the real scoreboard.

## Known risks

- macOS may ask for permission, or refuse, if the repo is inside Desktop, Documents
  or Downloads. Moving it to the home folder avoids that.
- The Dock may show Python's icon while the program runs.
