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
- [Known issues](docs/known-issues.md): bugs found while writing these docs; none are fixed yet

## Setup

The rink laptop is a 2014 MacBook Air. Its newest possible macOS is 11 (Big Sur).

1. **Install Python** if the program doesn't already run. Use the python.org
   installer, which includes the Tcl/Tk window toolkit. Python 3.12 is a safe
   choice for this laptop (3.12.10 was the last 3.12 release with a Mac
   installer); newer versions may need a newer macOS. No other packages are needed.
2. **Connect the laptop** to the scoreboard router.
3. **Start the program** in one of two ways:
   - **Double-click** `SMPScoreboardUI/Launch SMP Scoreboard.command`. A Terminal
     window opens too; leave it open, as closing it stops the scoreboard. If
     macOS blocks the file the first time, right-click it and choose Open.
   - **PyCharm:** open the `SMPScoreboardUI` folder and run `SMPScoreboardUI.py`.
     The working directory must be `SMPScoreboardUI`, or the program can't find
     `clock_config.ini` and won't start.

If double-clicking says you don't have permission, run
`chmod +x "Launch SMP Scoreboard.command"` in Terminal from that folder.

The button colors may not appear on a Mac. The buttons work the same.

The launcher hasn't been tested on a Mac yet, so try it before a game.

**On Windows**, install Python from python.org and use `Launch SMP Scoreboard.bat`.
The folder path is written inside that file, so edit it to match the computer.
On a Mac with macOS 15 or newer, also allow Terminal or PyCharm under System
Settings > Privacy & Security > Local Network.

## What's in the repo

| Path | Purpose |
|---|---|
| `SMPScoreboardUI/SMPScoreboardUI.py` | **The current program**: window, buttons, network |
| `SMPScoreboardUI/Launch SMP Scoreboard.command` | Mac launcher |
| `SMPScoreboardUI/scoreboardbackend.py` | Game rules: scores, clocks, penalties |
| `SMPScoreboardUI/clock_config.ini` | Period and penalty lengths, in seconds |
| `SMPScoreboardUI/SMPScoreboardUI_2024_Original.py` | Previous version, kept as a fallback with its own `.bat` |
| `SMPScoreboardUI/SMPScoreboardUI_2023.py` | Older version; won't open unless both controllers are reachable |
| `SMPScoreboardUI/auto_saved_data.bin` | Written each time the program closes; never read back |
| `SMPScoreboardUI/user_saved_data.bin` | Created by the Save Scoreboard button (not in the repo) |
| `NETGEAR_R7000_SMP_SB.cfg` | Router settings backup, restorable from the router's admin page |
| `RouterAdmin.txt` | Router login |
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
