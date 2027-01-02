# Technical reference

Describes `SMPScoreboardUI.py` and `scoreboardbackend.py`. Items marked
*(inferred)* are deduced from the code, not confirmed on the hardware.

## Structure

- `ScoreboardBackend` holds the game state and rules. It has no window or network
  code. It reads `clock_config.ini` from the **current directory** and stores the
  times in module-level globals.
- `Scoreboard` (a `tk.Tk` window) holds the widgets, timer and sockets. Nearly
  every button changes the backend, then calls `update_scoreboard()`, which
  refreshes the labels, builds the bytes and sends them.
- Some methods use the module-level name `scoreboard`, set only in the
  `__main__` block, instead of `self`. Anything importing the class must set it.

### Timer

`main_clock_start()` calls `update_scoreboard_with_timer()`, which schedules
itself again in 1000 ms, ticks the backend if the clock is running, and updates.
So the first tick happens the moment Start is pressed.

Stop cancels the timer. Reaching 0:00 does not: updates continue each second
without ticking, until Stop or Reset.

Everything runs on one thread. Each send sleeps for about 65 ms, a connection
attempt can block for 2 s per controller, and the end-of-period horn blocks for 3 s.

### Saved games

Save and auto-save use `pickle` on the whole backend object. Renaming the class,
its module or its attributes breaks old saves. Pickle files can run code when
loaded, so don't load one from an untrusted source.

## Network protocol

One TCP connection to each controller, port 994. Addresses are set in the
`__main__` block at the bottom of `SMPScoreboardUI.py`.

| Controller | Address | Shows |
|---|---|---|
| M9-2 | 192.168.7.3 | Clock, scores, period, horn |
| M12-5 | 192.168.7.4 | Penalty clocks, two per team |

Every update sends each controller its full state as 14 bytes:

```
'['  byte0  byte1 ... byte11  ']'
```

- Each byte is sent separately, 5 ms apart.
- There is no checksum, and the program never reads a reply.
- A data byte can equal `[` (0x5B) or `]` (0x5D), so a receiver should count
  bytes, not search for the brackets.
- Nothing is sent while the clock is stopped and no button is pressed.

Comments in the code mention HSPI (bytes 11 to 6) and VSPI (bytes 5 to 0). Those
are ESP32 terms, so the controllers are probably ESP32 boards *(inferred)*.

### M9-2 bytes

| Byte | Content | Encoding |
|---|---|---|
| 0 | Home score, tens | Reversed |
| 1 | Hundreds: bit 7 home, bit 0 guest (the scoreboard probably lacks these) | Bits |
| 2 | Guest score, tens | Standard |
| 3 | Unused | |
| 4 | Guest score, ones | Standard |
| 5 | Home score, ones | Standard |
| 6 | Clock, seconds ones | Standard |
| 7 | Clock, seconds tens | Standard |
| 8 | Period | Standard |
| 9 | Unused | |
| 10 | Clock, minutes ones | Standard |
| 11 | Bits 7-4: clock, minutes tens. Bits 3-1: "misc lights", lit only by Light Up. Bit 0: horn | Special |

### M12-5 bytes

All use the standard encoding.

| Penalty | Minutes | Seconds tens | Seconds ones |
|---|---|---|---|
| Home 1 | 11 | 10 | 9 |
| Home 2 | 2 | 1 | 0 |
| Guest 1 | 3 | 4 | 5 |
| Guest 2 | 6 | 7 | 8 |

These positions come from `convert_scoreboard_values_to_bytes()`. Comments in
`light_up_scoreboard()` label some differently; that is harmless, since it lights
everything.

### Digit encoding

Each bit is one segment of a seven-segment digit:

```
  AAA
 F   B
  GGG
 E   C
  DDD
```

- **Standard:** bit 0 = A, 1 = B, 2 = C, 3 = D, 4 = E, 5 = F, 6 = G, 7 = L.
- **Reversed** (home tens only): the same bits in the opposite order.
- **L** is on for every lit digit; the code doesn't say what it drives.
- **Blank** is 0. Leading zeros are blank for score tens and clock minutes tens.

| Digit | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Standard | BF | 86 | DB | CF | E6 | ED | FD | 87 | FF | EF |
| Reversed | FD | 61 | DB | F3 | 67 | B7 | BF | E1 | FF | F7 |

Clock minutes tens uses only four bits: `1` = 60, `2` = D0, `3` = 70, all on = F0.

## Differences between versions

- **2023:** no reconnect, status line or keyboard shortcuts.
- **2024 Original:** adds those three. Reconnect works only with the clock stopped,
  and the scoreboard's clock goes blank at 0:00.
- **Current:** colored buttons, larger text, reconnect at any time, 0:00 shown on
  the scoreboard. The Game Misconduct and Clear Penalty Clocks buttons are hidden
  (their `.grid()` lines are commented out).

The current and 2024 versions share `scoreboardbackend.py` and `clock_config.ini`,
so changes to those also affect the fallback. The 2023 version is in `old/` for
reference and needs those files beside it to run.
