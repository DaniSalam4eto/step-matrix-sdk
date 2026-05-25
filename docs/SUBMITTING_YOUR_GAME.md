# Submitting your game

Once your game works in the mirror and follows the rules in
[CONTRIBUTING.md](../CONTRIBUTING.md), this is how you get it in front of
the operator.

## Step 1 — final local check

```bash
python play.py games/your_game.py --windowed
```

Verify:

- The mirror window opens with no exceptions in the console.
- The game's `NAME` and `SUBTITLE` show up on the TV pane.
- You can play one round end-to-end.
- After the round ends, the game restarts cleanly.
- Esc closes the window without traceback.

## Step 2 — package the submission

Create a folder with:

```
your_game_name/
├── your_game.py            ← the single Python file
├── README.txt              ← one paragraph on how the game plays
├── data/                   ← any data files your game reads (optional)
│   └── ...
└── sound/                  ← any audio files (optional, see below)
    └── ...
```

Zip the folder. Keep it under ~5 MB unless you have a good reason — most
games are a single .py file under 50 KB.

**Don't include** the SDK source, the example games, your `.git` folder,
`__pycache__`, IDE folders, virtualenvs, or screenshots. Just your game.

## Step 3 — write the submission email

Subject: `Step Matrix game submission — <NAME>`

Body, in plain English, covering:

1. **Your name or nickname** (for credits — say "anonymous" if you prefer).
2. **One paragraph** on how the game plays — same content as your README.txt.
3. **Player count** — 1 player? 2-8? Either?
4. **Round length** — under a minute? exactly 30 seconds? endless?
5. **Dependencies** — list any third-party packages you import. If the
   answer is "just the standard library and the SDK", say so.
6. **Sound assets** — if you ship .wav files, say which library plays them
   (`pygame.mixer`, `simpleaudio`, etc.).
7. **Anything unusual** — if your game does something not covered by the
   defaults (sticky baselines, custom per-player sectors, asks the operator
   to enter a value via the keyboard, ...), call it out.
8. **Legal acceptance** — the email body **must** contain this exact
   sentence verbatim:

   > "I have read SUBMISSION_AGREEMENT.md and I agree to its terms for
   > this Submission."

   Submissions without this sentence are returned unread. The agreement
   itself is at the repo root: [SUBMISSION_AGREEMENT.md](../SUBMISSION_AGREEMENT.md).

Attach the zip.

Send to: **centralhexbank@gmail.com**

### Alternative: drop off a USB stick at VR Varna

If you live near Varna and would rather hand-deliver, bring a USB stick
with the same zip on it to the venue. Hand it to a staff member with
your name and a contact email written on it. Put the legal acceptance
sentence in a `submission.txt` inside the zip (since there's no email
body in this delivery method).

## Step 4 — wait for the review

A reviewer will:

1. Extract the zip on an offline machine.
2. Skim every `import` and every call to `open()`.
3. Run `python play.py games/your_game.py --windowed` against a fresh
   SDK clone.
4. Play a few rounds; intentionally try to break it (mash tiles, hold all
   sticky, Esc mid-round).
5. Either accept it or send it back with a short list of fixes.

If you don't hear back within two weeks, send a polite follow-up.

## Step 5 — after acceptance

Your game is added to the rotation at the next update window. You will get
an email confirming the date and time.

If you ever want to **update your game** later (bug fix, content addition,
new mechanic), email a new zip with the same subject line and the word
`update` appended: `Step Matrix game submission — <NAME> — update`. The
operator will diff against the version that's running and re-vet.

If you ever want your game **removed**, just say so. No questions asked.
