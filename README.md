# SMP Outdoor Scoreboard

Runs the outdoor hockey rink scoreboard from a laptop. A small Python window
controls the clock, scores, period, penalties and horn, and sends them over the
network to two controllers inside the scoreboard.

```
 Laptop (Python window) ---- NETGEAR R7000 router ----+---- "M9-2"  192.168.7.3:994   clock, scores, period, horn
                                                      +---- "M12-5" 192.168.7.4:994   penalty clocks
```

The program never talks to the router itself. The router only links the laptop
and the two controllers, so the laptop has to be on the router's network. No
internet connection is needed.

## Documentation

- [Operator guide](docs/operator-guide.md): running a game, and what to do when it won't connect
- [Technical reference](docs/technical.md): how the code works and what is sent to the scoreboard
- [Router](router/README.md): restoring its settings, and what not to change
- [Known issues](docs/known-issues.md): bugs found while writing these docs; none are fixed yet

## Setup

The rink laptop is a 2014 MacBook Air. Its newest possible macOS is 11 (Big Sur).

1. **Install Python** if the program doesn't already run. Use the python.org
   installer, which includes the Tcl/Tk window toolkit. Python 3.12 is a safe
   choice for this laptop (3.12.10 was the last 3.12 release with a Mac
   installer); newer versions may need a newer macOS. No other packages are needed.
2. **Connect the laptop** to the scoreboard router.
3. **Put the icon on the desktop.** Double-click `Install Desktop Icon.command`.
   You only need to do this once. If macOS blocks it, right-click it and choose Open.
4. **Start the program** by double-clicking **SMP Scoreboard** on the desktop.

Run the installer again if this folder moves or Python is reinstalled. There's no
need to after a `git pull` or a change to the clock times.

If the icon doesn't work, there are two other ways to start:

- **Double-click** `Launch SMP Scoreboard.command`. A Terminal window opens too;
  leave it open, as closing it stops the scoreboard.
- **PyCharm:** open the top folder of the repo and run `SMPScoreboardUI.py`. The
  working directory must be that same folder, or the program can't find
  `clock_config.ini` and won't start.

Close the scoreboard before starting it one of these ways. Unlike the icon, they
don't check whether it's already open.

If double-clicking a `.command` file says you don't have permission, open Terminal
in this folder and run `chmod +x *.command`.

The button colors may not appear on a Mac. The buttons work the same.

### Checking the icon on the MacBook

The icon hasn't been tested on a Mac yet. Check these before relying on it:

1. The installer finishes with "Done", and the icon looks right.
2. Double-clicking it opens the scoreboard with no Terminal window, and the
   scoreboard stays open.
3. Double-clicking it again while the scoreboard is open shows "The scoreboard is
   already open" and doesn't open a second one.
4. Save Scoreboard, close, reopen, then Load Scoreboard brings the game back.
5. It connects to the real scoreboard.

### Other computers

**On Windows**, install Python from python.org and use `Launch SMP Scoreboard.bat`.
On a Mac with macOS 15 or newer, also allow Terminal or PyCharm under System
Settings > Privacy & Security > Local Network.

## What's in the repo

| Path | Purpose |
|---|---|
| `SMPScoreboardUI.py` | **The current program**: window, buttons, network |
| `Install Desktop Icon.command` | Puts the SMP Scoreboard icon on a Mac's desktop |
| `Launch SMP Scoreboard.command` | Backup Mac launcher |
| `Launch SMP Scoreboard.bat` | Windows launcher |
| `scoreboardbackend.py` | Game rules: scores, clocks, penalties |
| `clock_config.ini` | Period and penalty lengths, in seconds |
| `SMPScoreboardUI_2024_Original.py` | Previous version, kept as a fallback with its own `.bat` |
| `old/SMPScoreboardUI_2023.py` | 2023 version, for reference only; it can't run from this folder |
| `auto_saved_data.bin` | Written each time the program closes; never read back (not in the repo) |
| `user_saved_data.bin` | Created by the Save Scoreboard button (not in the repo) |
| `router/` | Router settings backup and login, with restore steps |
| `tests/` | Automated tests |

The software running on the two controllers is **not in this repo**. If anyone
still has it, it is worth adding.

## Tests

From the top folder of the repo:

```
python3 -m unittest discover -s tests
```

On Windows, use `py` instead of `python3`. The tests need Python 3.8 or newer and
nothing else. They run the real program code with a pretend window and
scoreboard, so they are safe to run anywhere and never contact the real one.

A good run ends with `OK (expected failures=7)`. Those seven describe bugs in
[known issues](docs/known-issues.md). Once a bug is fixed its test reports
"unexpected success"; delete the `@unittest.expectedFailure` line above it.
