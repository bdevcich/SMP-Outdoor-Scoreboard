# Scoreboard router

A NETGEAR R7000 that links the laptop to the two controllers in the scoreboard.

| File | What it is |
|---|---|
| `NETGEAR_R7000_SMP_SB.cfg` | Backup of the router's settings |
| `RouterAdmin.txt` | Login for the router's admin page |

These are kept here on purpose, so they don't get lost. The repo is public, so
don't use these passwords for anything else.

## Restoring the backup

Use this if the router was reset, or replaced with another R7000. The backup is
not expected to work on other models.

1. Connect the laptop to the router, with a network cable if possible. A reset
   router uses the Wi-Fi name and password printed on its label.
2. Open `http://routerlogin.net` in a browser and log in. Use the login in
   `RouterAdmin.txt`; a router that has just been reset will ask you to set it up
   first.
3. Go to Advanced > Administration > Backup Settings. Choose the `.cfg` file and
   restore it. This replaces all the router's current settings, and it restarts.
4. Reconnect the laptop, start the scoreboard program and check that both
   controllers connect.

These steps are NETGEAR's usual ones and haven't been tried on this router.

With a different model, set it up by hand. The controllers must be reachable at
`192.168.7.3` and `192.168.7.4`. Using the same Wi-Fi name and password as the old
router is the safest choice, for the reason below.

## Before changing any settings

- **Don't change the Wi-Fi name or password** until you know how the controllers
  connect. If they use Wi-Fi, those details are probably stored in the
  controllers' software, which we don't have, and the scoreboard would go offline.
- Changing the admin password shouldn't affect the scoreboard. Update
  `RouterAdmin.txt` if you do.
- After any change, save a new backup from the same page and replace the `.cfg`
  file here.
