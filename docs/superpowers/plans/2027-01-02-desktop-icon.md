# Desktop Icon Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One double-click on a desktop icon starts the scoreboard on the rink MacBook.

**Architecture:** A bash installer, run once, writes `SMP Scoreboard.app` to the desktop. The app is a folder holding an `Info.plist`, an icon and a bash start script with the full paths to Python and this repo filled in. The start script runs the existing program and reports problems in a pop-up.

**Tech Stack:** bash, macOS built-ins (`osascript`, `sips`, `iconutil`), Python `unittest`.

**Spec:** `docs/superpowers/specs/2027-01-02-desktop-icon-design.md`

## Global Constraints

- Target: macOS 11 (Big Sur), 2014 MacBook Air. Scripts must work in bash 3.2.
- Do not change `SMPScoreboardUI.py`, `scoreboardbackend.py`, `clock_config.ini` or `Launch SMP Scoreboard.command`.
- App name: `SMP Scoreboard.app`, in `$HOME/Desktop`. Log: `$HOME/Library/Logs/SMP Scoreboard.log`.
- Icon: the existing `scoreboard_icon.png`, unchanged.
- No new dependencies. Tests run with `python3 -m unittest discover -s tests`.
- Commit on the `desktop-icon` branch with `git commit -s` and no co-author line (the owner's preference). Do not push.

## Review Focus

- Folder path contains spaces or an apostrophe: installs and starts normally.
- Icon clicked while the program is already open: says so; no second copy.
- Mac restarted or program crashed, leaving an old "running" marker: starts normally.
- Only an old Tk (8.5, Apple's own Python) is found: installer refuses and explains.
- Icon conversion fails: the app is still installed, with a plain icon and a warning.

---

### Task 1: Installer and app

**Files:**
- Create: `Install Desktop Icon.command` (mode 755)
- Test: `tests/test_installer.py`

**Interfaces:**
- Consumes: nothing.
- Produces: `Install Desktop Icon.command`, no arguments. Optional environment variable `SCOREBOARD_PYTHON` names the Python to try first. Exit 0 if the app was installed, 1 if not.

**Decisions:**

- *Finding Python.* Use the first of these where `import tkinter` works and `tkinter.TkVersion >= 8.6`: `$SCOREBOARD_PYTHON`, `/Library/Frameworks/Python.framework/Versions/Current/bin/python3`, `python3` on the PATH, `/usr/local/bin/python3`, `/opt/homebrew/bin/python3`. Store it as a full path. If none work, point to the Setup section of README.md and leave any existing app alone.
- *Building.* Build in a temporary folder, then replace the old app, so a failure never leaves half an app. Fill in paths with `printf %q`.
- *App contents.* `Contents/Info.plist`, `Contents/MacOS/scoreboard` (mode 755), `Contents/Resources/scoreboard.icns`. Plist keys: `CFBundleExecutable` scoreboard, `CFBundleIdentifier` local.smp.scoreboard, `CFBundleName` SMP Scoreboard, `CFBundleIconFile` scoreboard, `CFBundlePackageType` APPL, `LSUIElement` true (the start script has no window, so only the program itself appears in the Dock).
- *Icon.* Use `sips -z` to make 16, 32, 64 and 128 pixel copies in an `.iconset` folder (`icon_16x16`, `icon_32x32`, `icon_32x32@2x`, `icon_128x128`), then `iconutil -c icns`.
- *Warning.* If the repo is inside Desktop, Documents or Downloads, install anyway and say macOS may block it, and that moving the folder to the home folder and running the installer again fixes that.
- *Start script, in order:* folder missing → pop-up; Python or Tk missing → pop-up; already running → pop-up, exit 0; otherwise `cd` to the repo, run `SMPScoreboardUI.py` with output to the log, and show a pop-up if it exits non-zero.
- *Already running.* Keep the program's process id in `${TMPDIR:-/tmp}/smp-scoreboard.pid`. It counts as running only if that process exists and its `ps -o command=` contains `SMPScoreboardUI.py`.
- *Pop-ups.* `osascript` `display dialog`, title "SMP Scoreboard", with the message passed as an argument and never pasted into the AppleScript. Exact text:
  - Folder: `The scoreboard folder has moved or been deleted. Open the folder and run "Install Desktop Icon" again.`
  - Python: `Python could not be started. Open the scoreboard folder and run "Install Desktop Icon" again.`
  - Running: `The scoreboard is already open.`
  - Failed: `The scoreboard stopped because of a problem. Details are in <log path>`

**Test setup:** `InstallerTestCase` (skipped on Windows) makes a temp folder with a fake `$HOME` containing `Desktop`, and a repo copy named `Rink's Score Board` holding the installer, the icon and a stub `SMPScoreboardUI.py` that writes its working directory to `ran.txt`. A `bin` folder at the front of the PATH has stand-ins: `osascript` appends its arguments to `popups.txt`, `sips` and `iconutil` create their output files, and `python3` passes through to `sys.executable`. `SCOREBOARD_PYTHON` points at that `python3`. `TMPDIR` is inside the temp folder. Helpers: `install(**env) -> CompletedProcess`, `click() -> CompletedProcess` (runs `Contents/MacOS/scoreboard`), `popups() -> str`.

- [ ] **Step 1: Commit the approved design and this plan**

```bash
git add docs/superpowers && git commit -s -m "Add design and plan for a desktop icon"
```

- [ ] **Step 2: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_icon_starts_program_from_repo_folder` | install and click exit 0; `ran.txt` holds the repo path; no pop-ups |
| `test_app_is_complete` | `plistlib` reads the plist with the values above; its executable is executable and its icon exists |
| `test_reinstall_replaces_app` | a stray file put in the app is gone after a second install |
| `test_moved_folder` | rename the repo, click: non-zero, "has moved or been deleted" in pop-ups |
| `test_python_removed` | delete the `python3` stand-in, click: non-zero, "Python could not be started" |
| `test_program_failure_points_to_log` | stub raises `RuntimeError("boom")`: non-zero, pop-up has the log path, log contains "boom" |
| `test_second_click_does_not_open_second_copy` | with a stub that sleeps, a second click exits 0 with "already open"; the stub ran once |
| `test_stale_marker_is_ignored` | pid file holds the test's own pid: the program still starts |
| `test_icon_failure_still_installs` | `iconutil` stand-in exits 1: install exits 0, prints "plain icon", click works |
| `test_old_tk_is_refused` | every Python found reports Tk 8.5: exit 1, output mentions README.md, no app on the desktop. Skip if a real Python exists at one of the fixed paths |
| `test_warns_when_repo_is_in_documents` | repo under `$HOME/Documents`: exit 0, output contains "may block" |

- [ ] **Step 3: Run them to make sure they fail**

Run: `python3 -m unittest discover -s tests -k Installer`
Expected: every test fails because `Install Desktop Icon.command` doesn't exist.

- [ ] **Step 4: Write `Install Desktop Icon.command`** following the decisions above, and make it executable. End with a "Done" message naming the icon.

- [ ] **Step 5: Run everything**

Run: `python3 -m unittest discover -s tests && bash -n "Install Desktop Icon.command"`
Expected: `OK (expected failures=7)`

- [ ] **Step 6: Commit**

```bash
git add "Install Desktop Icon.command" tests/test_installer.py
git commit -s -m "Add an installer for a desktop icon on the Mac"
```

### Task 2: Documentation

**Files:**
- Modify: `README.md` (Setup step 3, file table)
- Modify: `docs/operator-guide.md` ("Before the game" step 2, "If it won't connect")

**Interfaces:**
- Consumes: installer name, app name, log path and pop-up text from Task 1.
- Produces: nothing used by code.

- [ ] **Step 1: README.** Make the desktop icon the first way to start: run `Install Desktop Icon.command` once (right-click > Open if macOS blocks it), then use the icon. Say to run it again if the folder moves or Python is reinstalled, but not after `git pull` or clock time edits. Keep the `.command` launcher as the backup and PyCharm last. Add the installer to the file table. Say it hasn't been tested on a Mac yet.
- [ ] **Step 2: README, "Checking the icon on the MacBook".** Add the five hand checks from the spec's Testing section.
- [ ] **Step 3: Operator guide.** Starting is "double-click **SMP Scoreboard** on the desktop". Add a short table of the four pop-ups and what to do for each.
- [ ] **Step 4: Check and commit**

Run: `python3 -m unittest discover -s tests`, and check that each file name in the docs exists.

```bash
git add README.md docs/operator-guide.md
git commit -s -m "Document the desktop icon"
```
