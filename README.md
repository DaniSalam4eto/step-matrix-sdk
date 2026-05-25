# Step Matrix Game SDK

Build custom games for the VR Varna Step Matrix — a 16 x 33 LED step-floor
where every tile is an RGB-LED panel with a capacitive touch sensor under it.
This repository is the official toolkit for community game authors. Write your
game on any laptop, test it in mirror mode using mouse clicks as foot-steps,
and submit the finished file to be reviewed and run on the real floor.

> **Heads up:** this SDK contains everything you need to design and locally
> test a game. It does **not** include the engine that drives the physical
> floor — that part is proprietary. The interface here is identical to what
> the real engine expects, so a game that works in the mirror will run on the
> floor without changes.

## What you can do with this SDK

- Write a Python file that subclasses `Game` and implements three methods.
- Run it against the mirror window on your own computer — no hardware needed.
- Submit the finished file to be vetted and merged into the real installation.

## What you cannot do with this SDK

- Talk to the LED floor or any controller protocol.
- Read or modify the real engine's games, scenes, attract loop, or pcap
  captures. None of that ships here.
- Reverse-engineer the floor's wire protocol. The SDK simulates input and
  output at the game-logic level only.

## Quickstart

Requires Python 3.10+ and Tkinter (bundled with the standard Python.org
installer on Windows and macOS; on Linux: `sudo apt install python3-tk`).

```bash
git clone https://github.com/centralhexbank/step-matrix-sdk
cd step-matrix-sdk
python play.py --list           # see what's in games/
python play.py --windowed       # run the first example in a window
python play.py --game ExamplePaint
```

Mirror controls:

| Action                  | Effect                                           |
|-------------------------|--------------------------------------------------|
| Left-click + hold       | one foot down on the tile under the cursor      |
| Left-click + drag       | the held tile follows the cursor                |
| Shift + left-click      | toggle a tile sticky (stays down across release)|
| Right-click / C         | clear all held and sticky tiles                 |
| F11                     | toggle fullscreen                               |
| Esc                     | quit                                             |

## Writing your first game

Copy `games/_template_game.py` to a new file (any name without a leading
underscore), rename the class, and implement `update()` and `render()`. Then:

```bash
python play.py games/my_game.py
```

For the full walkthrough see [docs/GAME_DEV_GUIDE.md](docs/GAME_DEV_GUIDE.md).

## Writing your game with an AI assistant

The SDK is designed to be readable by AI coding assistants. A
[`CLAUDE.md`](CLAUDE.md) at the repo root briefs Claude Code, Cursor,
GitHub Copilot, ChatGPT, and similar tools on what the project is, the
authoring contract, and what they should refuse.

A typical AI-assisted session: open the repo in your editor, tell the
assistant *"Read CLAUDE.md and docs/GAME_DEV_GUIDE.md, then help me
build a game where [your idea]"*, iterate with `python play.py
games/<file>.py --windowed`. The mirror's instant feedback makes the
loop fast.

## Documentation

- [docs/HARDWARE.md](docs/HARDWARE.md) — physical layout, coordinate system, viewing angle
- [docs/GAME_DEV_GUIDE.md](docs/GAME_DEV_GUIDE.md) — step-by-step authoring guide
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) — `Game`, `Framebuffer`, `InputState`
- [docs/TESTING_LOCALLY.md](docs/TESTING_LOCALLY.md) — how the mirror simulates the floor
- [docs/SUBMITTING_YOUR_GAME.md](docs/SUBMITTING_YOUR_GAME.md) — how to send your game to be run on the real floor
- [CONTRIBUTING.md](CONTRIBUTING.md) — submission rules and the review process
- [SUBMISSION_AGREEMENT.md](SUBMISSION_AGREEMENT.md) — legal terms a game submission accepts
- [CLAUDE.md](CLAUDE.md) — instructions for AI assistants working in this repo

## Licences

Two distinct licences apply, depending on which part of the project you
are interacting with:

- **The SDK** (this repository's source) is licensed under **MIT** —
  see [LICENSE](LICENSE). Fork it, modify it, ship it, embed it in
  your own things.
- **Games submitted to be run on the VR Varna installation** are
  covered by [SUBMISSION_AGREEMENT.md](SUBMISSION_AGREEMENT.md). The
  short version: you keep copyright, but VR Varna gets a perpetual,
  worldwide, royalty-free, non-exclusive licence to use, modify,
  remix, and commercialise the submitted version. You can still use
  your own game elsewhere; you cannot stop VR Varna from continuing
  to use what was accepted.

The proprietary engine that drives the real installation is **not**
covered by either licence above. It is not part of this repository.

## Credits

Step Matrix is an installation at VR Varna. The SDK is published so the
community can extend it with new games.
