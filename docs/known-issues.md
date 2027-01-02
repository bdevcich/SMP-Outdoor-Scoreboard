# Known issues

Found by reading and testing `SMPScoreboardUI.py` and `scoreboardbackend.py`.
**Nothing here has been fixed**, and nothing has been checked on the real
scoreboard. Issues 1-8 were reproduced in software: 5 by hand, the others with
automated tests. Issues 9-11 come from reading the files.

## Affects games

**1. Hundreds lights stick on.** The hundreds byte is never cleared. After Light
Up Scoreboard, or after a score drops back below 100, the hundreds lights stay on
until the program restarts. With the guest score at 100 or more, the byte also
grows by 1 on every update, lighting wrong segments and eventually causing an
error that stops updates to the scoreboard.
*Fix:* set `data_m9_2[1] = 0` before building the scores.

**2. The window may not close if the connection was just lost.** The "blank the
scoreboard" step on closing fails, so auto-save and closing never happen.
*Workaround:* press a + or − button so the program notices the loss, then close.
*Fix:* catch socket errors in `turn_off_scoreboard_via_sockets()`. The data-byte
sends in `send_data_via_sockets()` are missing the same protection.

**3. A bad custom time sounds the horn.** With the clock at 0:00, pushing an empty
box or a time with no colon sets the clock to 0:00 and sounds the horn for 3 seconds.
*Fix:* ignore the push when the time isn't valid.

**4. Start takes off a second immediately.** Each start costs up to a second,
about half a second on average, so a period with 30 stoppages runs roughly 15
seconds short. Clicking Start while the clock is already running also takes off a
second per click.
*Fix:* make the first tick one second after Start, and ignore Start while running.

**5. Typing in the custom time box controls the clock.** Space and the arrow keys
start and stop the clock even while editing the time.
*Fix:* ignore those shortcuts when the time box has focus.

## Minor

**6. Closing leaves the scoreboard lit if only one controller is connected.** It
is only blanked when both are.

**7. Penalties ending in the same second.** When two neighboring penalties for one
team end together, the second stays as 0:00 until the next tick.
*Cause:* `update_clocks()` removes items from a list while looping over it.

**8. Ten-minute penalties become 9:59**, the most the scoreboard can show. This
matters only for custom times, as the Misconduct button is hidden.

## Setup and security

**9. The router login is in the repo**, in `RouterAdmin.txt`, and the router backup
probably contains the Wi-Fi password too. If the repo is or ever was public, change
both passwords. Deleting the files doesn't remove them from git history.

**10. The Windows shortcuts point at specific laptops.** They don't matter on the
rink's Mac, which uses the `.command` launcher. Both `.bat` files and both `.lnk`
shortcuts contain full paths to a particular user's folders, and the Quick Time
Settings shortcut points at a different user's than the others. They break if the
folder moves. In the `.bat` files, `py "%~dp0SMPScoreboardUI.py"` would work anywhere.

**11. Auto-save is never loaded.** The loading code is commented out, so after a
crash or restart the game must be re-entered unless Save Scoreboard was used. A
crash doesn't write the auto-save either; only a normal close does.
