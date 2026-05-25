# Security review

This document describes the review process that every submitted game goes
through before being run on the real floor. It is public so contributors
know exactly what is checked and why; following the [contribution rules](../CONTRIBUTING.md)
makes the review fast.

## The review machine

All review happens on a dedicated review machine that is **not connected**
to the same network as the floor's control PC. The review machine:

- Has the SDK installed.
- Has no credentials for the floor's controllers.
- Has no shared filesystem with the control PC.
- Has internet access disabled during code review.
- Runs every submission inside a fresh user account.

The review machine exists so that even if a submission contains malicious
code that beats the static checks, it cannot reach the floor.

## What the reviewer looks at

### 1. Imports

Every `import` statement is read. The reviewer compares against an
allow-list:

**Always allowed**: `stepmatrix.*`, Python standard library modules that
don't open files outside the game's folder, don't open sockets, and don't
spawn processes (`math`, `random`, `time`, `colorsys`, `dataclasses`,
`typing`, `enum`, `functools`, `itertools`, `collections`, `array`,
`heapq`, `bisect`, `string`, `json` for the game's own data files, `re`,
`copy`, `abc`, `weakref`).

**Allowed if flagged in the submission email**: `pygame.mixer` (audio),
`simpleaudio`, `wave` (read only).

**Rejected on sight**: `socket`, `urllib`, `urllib3`, `requests`, `http`,
`http.client`, `aiohttp`, `httpx`, `websockets`, `ftplib`, `smtplib`,
`poplib`, `imaplib`, `nntplib`, `telnetlib`, `ssl`, `paramiko`, `fabric`,
`pysmb`, anything network-related. `subprocess`, `os.system`, `os.popen`,
`pty`, `pexpect`, `multiprocessing.Process`, `ctypes`, `cffi`,
`win32api`/`pywin32` (anything that calls into the OS at process level).
`pickle.load`, `marshal.loads`, `yaml.load` (use `yaml.safe_load`).
`importlib` (no dynamic module loading). `__import__` of user data.
`exec`, `eval`, `compile`.

If any import is on the rejected list the submission is rejected without
further reading.

### 2. File I/O

Every call to `open()` and every `pathlib.Path(...).write_*` / `.read_*`
is read.

**Allowed paths**:
- Anything **read-only** under the game's own folder.
- Writes to `data/<game_name>/<filename>`, where `<game_name>` matches
  the submitted package name. Filenames must be relative, with no `..` or
  absolute components.

**Rejected**:
- Writes to `~`, `$HOME`, `%USERPROFILE%`, `/tmp`, `C:\`, absolute paths,
  paths containing `..`.
- Reads from `/etc`, `/proc`, `/sys`, `C:\Windows`, `C:\Users\<other>`,
  the user's home directory outside the game folder.
- Anything that opens a device file (`/dev/*`, `\\.\PHYSICALDRIVE*`).

### 3. The render loop

The reviewer looks at the absolute maximum brightness your `render()` can
produce, sustained over time.

- A fill at `(255, 255, 255)` lit for more than 2 seconds → reject.
- A fill at `(255, 0, 0)` (or any single primary) lit at full brightness
  for more than 5 seconds → reject.
- Sub-second flashes at full brightness → fine.
- Backgrounds at any colour at < 30% brightness → fine.
- Per-tile dynamic content at any brightness → fine.

If your game's worst-case frame is hard to determine from reading the code,
the reviewer runs the game and observes.

### 4. The update loop

The reviewer looks for tight loops or `while True:` constructs in
`update()`. The host gives you one tick per frame; if you block inside it,
the whole engine stalls.

Rejected: anything that does `time.sleep()` inside `update()` (use state
machines instead). Anything that does `while not <condition>:` without an
external advancement (use `if` and check again next frame). Any thread
created from inside the game.

### 5. The crash surface

The reviewer mashes input for a couple of minutes:

- Hold every tile simultaneously.
- Press the same tile 50 times in a second.
- Press during every state transition.
- Force `finished` to flip on the first tick.

The game should never raise an unhandled exception. The host catches them
and prints a traceback but tries to keep ticking; a game that raises every
frame will spam the console and degrade the experience.

### 6. State exposure

Does the game write anything to disk that contains personal data about
players? (Player IDs are tile coordinates, not identities — but if you
collect "Player 1's name" via the keyboard, where does it go?) The
reviewer asks whether the data is necessary, where it's stored, and
whether it's deleted later.

## Outcomes

- **Accept** — the game is queued for the next update window.
- **Accept with edits** — the reviewer makes a small change (typo, wrong
  colour constant, etc.) and notes it in the acceptance email.
- **Send back** — the reviewer lists what to fix and you re-submit when
  ready.
- **Reject** — the submission breaks one of the hard "no" rules. The
  reviewer explains which one. Re-submission is welcome.

## How to make the review fast

- Keep your code under 500 lines if possible. Long games are not better
  games on a floor with one screen.
- Comment any choice that looks suspicious if you didn't have context
  (e.g. "this opens a json file because that's where I store the high
  score").
- Don't strip imports you actually use — the reviewer is looking for
  *unused* `import socket` more than missing ones.
- Don't submit obfuscated or auto-generated code. The reviewer will reject
  anything they can't read in a sitting.
