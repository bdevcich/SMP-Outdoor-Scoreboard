# Known issues

Found by reading and testing `SMPScoreboardUI.py` and `scoreboardbackend.py`.
**None of the program's bugs have been fixed**, and nothing has been checked on the real
scoreboard. Issues 1-8 were reproduced in software: 5 by hand, the others with
automated tests. Issues 9-10 come from reading the files. The tests refer to these
numbers, so they stay the same when an issue moves.

## Affects games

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

**1. Hundreds lights stick on.** Probably invisible: the scoreboard is not believed
to have a hundreds digit. To check, press Light Up Scoreboard and look for a "1" in
front of either score. The program never clears the hundreds byte, so it stays set
after Light Up Scoreboard, or after a score drops back below 100, until the program
restarts. With the guest score at 100 or more, it also grows by 1 on every update and
after about 255 updates causes an error that stops updates to the scoreboard.
*Fix:* set `data_m9_2[1] = 0` before building the scores.

**6. Closing leaves the scoreboard lit if only one controller is connected.** It
is only blanked when both are.

**7. Penalties ending in the same second.** When two neighboring penalties for one
team end together, the second stays as 0:00 until the next tick.
*Cause:* `update_clocks()` removes items from a list while looping over it.

**8. Ten-minute penalties become 9:59**, the most the scoreboard can show. This
matters only for custom times, as the Misconduct button is hidden.

## Setup and security

**9. The router login and settings backup are in a public repo.** This is
deliberate: losing them is the bigger worry. Don't use those passwords anywhere
else, and read [the router notes](../router/README.md) before changing any.

**10. Auto-save is never loaded.** The loading code is commented out, so after a
crash or restart the game must be re-entered unless Save Scoreboard was used. A
crash doesn't write the auto-save either; only a normal close does.
