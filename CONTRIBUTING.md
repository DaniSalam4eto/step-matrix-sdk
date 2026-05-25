# Contributing a game

Thank you for wanting to make a game for the Step Matrix. This document
explains the rules a submission has to follow and the process for getting it
in front of the operator.

## Submission process

1. Develop your game locally using the mirror runner (`play.py`).
2. Make sure it follows the **rules** below.
3. Read [SUBMISSION_AGREEMENT.md](SUBMISSION_AGREEMENT.md) — the legal
   terms under which your game would be accepted. Submissions that do
   not accept these terms are returned unread.
4. Zip the **single .py file** of your game (plus any small asset files
   it strictly needs — fonts, json data, png sprites). Do not include
   the SDK or example games in the zip.
5. Deliver the zip either by:
   - **Email** to **centralhexbank@gmail.com** with subject
     `Step Matrix game submission — <your game's name>`.
   - **USB stick at VR Varna** in person — handed to a staff member,
     clearly labelled with your name / contact email.

   The email body (or, for USB submissions, a `submission.txt` inside
   the zip) **must** contain this exact sentence:

   > "I have read SUBMISSION_AGREEMENT.md and I agree to its terms for
   > this Submission."

6. The operator reviews the code on an offline machine. If accepted,
   your game is added to the rotation at the next update window.

You will hear back either way within a couple of weeks. Don't take a
rejection personally — the rules below exist because the floor runs in
a public venue and we have to be conservative about what runs on it.

## Using an AI assistant

You are welcome — encouraged, even — to write your game with help from
an AI coding assistant (Claude Code, Cursor, GitHub Copilot, ChatGPT,
etc.). The SDK ships a `CLAUDE.md` at the repo root that tells the
assistant exactly what the project is, what to do, and what to refuse;
point your assistant at it as a first step.

A typical AI-assisted workflow:

1. Open this repo in your editor.
2. Tell the assistant: *"Read CLAUDE.md and docs/GAME_DEV_GUIDE.md.
   Then help me build a game where [your idea]."*
3. Test what it produces with `python play.py games/<your_file>.py --windowed`.
4. Iterate. The mirror window's instant feedback makes this fast.

Submissions written with AI assistance are reviewed by the same rules
as anything else. The operator does not care whether a human or an AI
typed the code; they care that the rules are followed.

## Rules

A submission is **rejected on first read** if it does any of the following.

### Hard "no"

- **No network access.** No `socket`, `urllib`, `requests`, `http`, `ssl`,
  `ftplib`, `smtplib`, `ssh`, websockets, gRPC, anything that opens an inbound
  or outbound connection.
- **No subprocess or shell.** No `subprocess`, `os.system`, `os.popen`,
  `pty`, `pexpect`, `shutil.copy*`, `ctypes`/`cffi` calls into the OS,
  no spawning binaries.
- **No `exec`, `eval`, `compile`, or `__import__` of user data.** Don't
  generate code at runtime. Don't load modules from disk paths the user can
  influence.
- **No file writes outside a `data/<your_game_name>/` subdirectory.** Reads
  may go anywhere inside the game's own folder. No absolute paths. No
  `~`/home-directory writes.
- **No raw `pickle.load` on anything you didn't write.** Use `json` for
  persistent data.
- **No reflective metaprogramming on `stepmatrix.*`.** Don't monkey-patch
  the SDK; if you need a feature the SDK doesn't expose, ask for it in your
  submission email.
- **No third-party packages outside the Python standard library** unless
  you flagged them in the submission email and they are pure-Python.
  `pygame.mixer` is OK for sound. Anything that ships a wheel with native
  code (`numpy`, `pillow` for non-trivial things, `cv2`, ...) needs prior
  agreement.

### Hard "no" for the floor's safety

- **No sustained full-brightness whitewash.** Filling the whole floor with
  RGB(255,255,255) for more than ~2 seconds risks heat and current spikes.
  If you want a flash, keep it under 0.5 s.
- **No infinitely-tight loops in `update()`.** Always respect the `dt`
  parameter; never spin on `time.sleep(0)` or `while True:` blocks.
- **No `threading.Thread` or `multiprocessing` from inside your Game.**
  The host tick is single-threaded by design.

### Required

- `Game.NAME` and `Game.SUBTITLE` set to readable English (or Bulgarian)
  strings under ~40 chars each.
- `Game.SELECTOR_COLOR` set to an RGB tuple that's visually distinct from
  pure black and pure white.
- `Game.finished` eventually becomes True OR the game is explicitly marked
  as "endless" in your submission email.
- A short README inside your zip explaining how the game plays and how to
  win. One paragraph is fine.
- Your game runs cleanly with `python play.py games/<your_file>.py` on a
  fresh clone of this SDK — no missing imports, no exceptions in the
  console.

### Recommended

- Use the `dt` parameter for any motion or animation — never assume a fixed
  framerate.
- Use `inp.entered` / `inp.released` for one-shot events; `inp.pressed` for
  "currently held".
- Test the game in a smaller window first (`--windowed`) — performance
  problems show up faster.
- Print nothing to stdout once your game is in `PLAY` state. The floor's
  control PC console is shared between games.

## Code style

We don't enforce a formatter. Just keep it readable:

- 4-space indent.
- Docstring on the class explaining the game.
- Constants at module top, in CAPS.
- Use Python 3.10+ syntax (`list[int]`, `tuple[int, int]`, `match`/`case`).

## What the review looks at

When your game arrives, it is reviewed against [the security checklist](docs/SECURITY_REVIEW.md)
on an offline machine before anything is connected to the floor. The reviewer
will look at:

1. Every `import` statement.
2. Every string passed to `open()`.
3. Every loop in `update()` (rate-limited?).
4. The brightest, longest-lit frame your `render()` can produce.
5. What happens when you spam input.
6. Whether the game ever hangs, raises, or refuses to finish.

If any of these raise a question that can't be answered from the code, the
submission is sent back with notes.

## Licence of your contribution

The full terms are in [SUBMISSION_AGREEMENT.md](SUBMISSION_AGREEMENT.md).
The short version:

- **You keep copyright** on your game. We do not claim ownership.
- **You grant VR Varna a perpetual, irrevocable, worldwide,
  royalty-free, non-exclusive licence** to run, modify, remix,
  combine, distribute, monetise, and sublicense your game, on the
  installation and anywhere else, with no obligation to share revenue
  or seek further permission. This licence cannot be revoked once
  your submission has been accepted.
- **You confirm the work is yours** and that you have not made any
  conflicting exclusive promises about it.
- **Acceptance is at the operator's sole discretion.** No submission
  has a right to be included or kept in rotation.
- **You may still use your own game elsewhere** — the licence is
  non-exclusive — but you cannot stop VR Varna from continuing to use
  the version you sent.

The legal text in `SUBMISSION_AGREEMENT.md` is what controls. The
summary above is just a reading aid. By transmitting a submission with
the acceptance sentence (see process step 5) you accept the agreement.
