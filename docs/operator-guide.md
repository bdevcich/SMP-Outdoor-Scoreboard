# Operator guide

## Before the game

1. Power on the scoreboard and router, and connect the laptop to the router.
2. Double-click **SMP Scoreboard** on the desktop. It can take about 4 seconds to open if the scoreboard is
   unreachable.
3. Check the status line above the Horn button. It should read
   **Connected (M9-2 & M12-5)**.

| Status | Meaning |
|---|---|
| Connected (M9-2 & M12-5) | Everything works |
| Connected (M9-2 Only) | No penalty clocks on the scoreboard |
| Connected (M12-5 Only) | Only penalty clocks on the scoreboard |
| Not Connected | The window works, but the scoreboard gets nothing |

The status only changes when something is sent, so it can be out of date while
the clock is stopped.

## Running the game

| To do this | Use |
|---|---|
| Start / stop the clock | **Start** / **Stop**, or **Space** to toggle |
| Start only / stop only | **Right arrow** / **Left arrow** |
| Change a score or the period | The − and + buttons beside it |
| Sound the horn | Hold **Horn** |
| Set the clock | Get it to 0:00, then **Push** beside Warm Up, Period, Intermission, Overtime or Custom Time |
| Get the clock to 0:00 early | **Stop**, then **Clear Main Clock** (no horn) |
| Add a penalty | **Push** on the far left (home) or far right (guest) of the Minor, Major or Custom Time row |
| Remove a penalty | The clear button beside it |
| Hold penalties while the clock runs | **Disable Penalty Clocks**; press again to resume |
| Start a new game | Get the clock to 0:00, then **Reset Scoreboard** |

Good to know:

- **Clock Push buttons and Reset do nothing unless the clock is at 0:00.** This
  prevents accidents mid-period.
- At 0:00 the horn sounds for 3 seconds. The window freezes during that time.
- Penalties only run while the main clock runs.
- The scoreboard shows two penalties per team and the window shows four. Later
  ones move up as earlier ones end, **but all of them count down at once**,
  including those not yet on the scoreboard.
- Limits: clock 39:59, penalty 9:59, score 199, period 9.
- Type custom times as `minutes:seconds`, for example `7:30`. An empty box, or a
  time with no colon, sets the clock to 0:00 and sounds the horn.
- While the cursor is in the custom time box, Space and the arrow keys still
  start and stop the clock.
- Press **Start** once. Each extra press while the clock runs takes off a second.

## Other buttons

- **Save Scoreboard / Load Scoreboard** store and restore one game. Each save
  replaces the last. Load does nothing if nothing has been saved.
- **Light Up Scoreboard** turns on every light to check for dead ones. The clock
  must be stopped. The display goes back to normal at the next change, such as
  pressing + or − or starting the clock.
- **Reconnect Scoreboard** retries whichever connection is lost. The window may
  freeze for up to 4 seconds. The status updates at the next change or clock tick.

## Changing period and penalty lengths

Edit `clock_config.ini` in TextEdit, then restart the program.
Times are whole seconds: minutes × 60, so 12:00 is `720`.

## If it won't start

| Message | What to do |
|---|---|
| The scoreboard is already open | Look for its window, or click its icon in the Dock |
| The scoreboard folder has moved or been deleted | Find the scoreboard folder and double-click `Install Desktop Icon.command` in it |
| Python could not be started | Do the same. If that doesn't help, reinstall Python (see the [README](../README.md)) |
| The scoreboard stopped because of a problem | Try once more. If it happens again, use `Launch SMP Scoreboard.command` in the scoreboard folder, and keep the log file the message names |

## If it won't connect

1. Check that the scoreboard and router have power.
2. Check that the laptop is on the scoreboard router's network, not another Wi-Fi.
3. Press **Reconnect Scoreboard**, then change something, such as the period up
   and back down, to refresh the status.
4. In Terminal, try `ping -c 4 192.168.7.3` and `ping -c 4 192.168.7.4`.
   - Neither replies: suspect the laptop's network, the router or scoreboard power.
   - One replies: suspect the other controller or its connection.
   - Both reply: close any other copy of the program, then restart the scoreboard
     and this program.
5. If the router was reset or replaced, follow the
   [router instructions](../router/README.md). The controllers must be at the two
   addresses above.

If the connection drops mid-game, keep going: the window still keeps score and
time, and the scoreboard catches up after reconnecting.

If the window won't close, press any + or − button, then close it again.
