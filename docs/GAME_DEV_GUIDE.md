# Game development guide

This walks you from a fresh clone to a playable game in about twenty
minutes. It assumes you can write Python.

## Prerequisites

- Python 3.10 or newer (3.12 recommended).
- Tkinter (bundled with the python.org installer; on Debian / Ubuntu:
  `sudo apt install python3-tk`).
- Any text editor.

Clone the SDK and confirm it runs:

```bash
git clone https://github.com/centralhexbank/step-matrix-sdk
cd step-matrix-sdk
python play.py --list
python play.py --windowed
```

You should see a tall grid window with a pulsing tile. Click around — the
mouse acts as one foot. Esc quits.

## Step 1 — copy the template

```bash
cp games/_template_game.py games/rainbow_chase.py
```

(Use any name without a leading underscore.)

Open `games/rainbow_chase.py` and rename the class to match:

```python
class RainbowChase(Game):
    NAME = "Rainbow Chase"
    SUBTITLE = "Step on the tile that matches your colour"
    SELECTOR_COLOR = (255, 80, 200)
```

`NAME` and `SUBTITLE` show up on the floor's game selector. Keep them short.
`SELECTOR_COLOR` is the colour the selector paints your game's tile-block
in — pick something distinct.

## Step 2 — implement the loop

A `Game` is three things plus the metadata:

1. `update(dt, inp)` — advance state by `dt` seconds, reading `inp`.
2. `render(fb)` — paint the floor for this frame.
3. `finished` — a `@property` that returns True when the game is over.

Read the [API_REFERENCE.md](API_REFERENCE.md) for the full surface; here's
a minimal "step on the lit tile" version:

```python
import random
from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext, RoundResult
from stepmatrix.input import InputState


class RainbowChase(Game):
    NAME = "Rainbow Chase"
    SUBTITLE = "Step on the lit tile"
    SELECTOR_COLOR = (255, 80, 200)

    def __init__(self, ctx: GameContext) -> None:
        super().__init__(ctx)
        self.rng = random.Random()
        self.target = self._new_target()
        self.score = 0
        self.time_left = 30.0

    def _new_target(self):
        return (self.rng.randrange(self.ctx.cols),
                self.rng.randrange(self.ctx.rows))

    def update(self, dt: float, inp: InputState) -> None:
        self.time_left -= dt
        if self.target in inp.entered:
            self.score += 1
            self.target = self._new_target()

    def render(self, fb: Framebuffer) -> None:
        fb.clear()
        col, row = self.target
        fb.set(col, row, (0, 255, 80))

    @property
    def finished(self) -> bool:
        return self.time_left <= 0
```

Run it:

```bash
python play.py games/rainbow_chase.py
```

Click the green tile. Your score lives in `self.score`; it just isn't shown
yet. Read on.

## Step 3 — paint the secondary display

The real installation has a TV next to the floor. The mirror gives you a
panel to the right of the floor that mirrors it. Override `render_tv`:

```python
def render_tv(self, surface: DisplayBackend) -> None:
    w, h = surface.size()
    surface.fill((10, 6, 16))
    surface.draw_text(self.NAME, (w // 2, h // 6),
                      color=(220, 220, 220),
                      size=max(28, h // 14), center=True)
    surface.draw_text(f"Score   {self.score}",
                      (w // 2, h // 2),
                      color=(0, 255, 80),
                      size=max(56, h // 7), center=True)
    surface.draw_text(f"{self.time_left:0.1f}s",
                      (w // 2, int(h * 0.75)),
                      color=(180, 200, 220),
                      size=max(18, h // 26), center=True)
```

Re-run. The right pane now shows your score.

## Step 4 — read input properly

The InputState has three sides:

- `inp.pressed` — currently held tiles. Use for "am I on a safe tile?" checks.
- `inp.entered` — tiles that became pressed this tick. Use for scoring,
  edge-triggered events ("they just stepped here, +1 point").
- `inp.released` — tiles that lifted this tick.
- `inp.held_ms[tile]` — how long, in milliseconds, the tile has been
  continuously held. Use for "hold to confirm" actions.

A "step on the tile, hold for 1.5 seconds to confirm" pattern:

```python
def update(self, dt: float, inp: InputState) -> None:
    for tile in inp.pressed:
        if tile == self.confirm_tile and inp.held_ms.get(tile, 0) >= 1500:
            self._confirm()
            break
```

## Step 5 — use `dt`, never wall-clock for motion

`dt` is the seconds elapsed since the last tick. Real installations and the
mirror run at different framerates; if you assume "60 fps" you'll get
either a sluggish or a sprinting game on the floor.

Right:

```python
self.scroll_x += SCROLL_SPEED_TILES_PER_S * dt
```

Wrong:

```python
self.scroll_x += 0.05      # depends on framerate, not on time
```

`time.time()` is fine for **animations** that aren't part of game logic
(pulsing colours, hue cycles) — the result looks the same on any
framerate. Just don't *advance state* with it.

## Step 6 — end the game

Set `self._done = True` (or whatever flag) once your win/lose condition
fires; return True from `finished`. The host calls `on_exit()`, then
constructs a fresh instance of your game class and starts it again.

If you want to inform the surrounding tournament logic about who won and by
how much, return a populated `RoundResult` from `on_exit()`:

```python
def on_exit(self) -> RoundResult:
    return RoundResult(scores={1: self.score},
                       duration_s=30.0 - self.time_left)
```

Single-player games can return an empty result; nothing reads it.

## Step 7 — render performance

For a 16x33 floor at 30 fps you have ~33 ms per frame to render 528 pixels.
Almost anything reasonable fits.

Pitfalls:

- **Don't `clear()` and repaint a `fill()` if you only changed two pixels.**
  Tkinter is faster than people fear, but it's not free.
- **Don't call `time.time()` inside the inner pixel loop** — call it once
  per frame and pass the value into your loop.
- **Don't construct a new `Framebuffer`** inside `render()` and copy it
  over the host's. The host hands you one each frame; just write to it.

## Step 8 — try the examples

Read the source of:

- `games/example_chase.py` — a real game with state machine, scoring,
  difficulty ramp, TV display.
- `games/example_paint.py` — endless sandbox demonstrating colour cycling
  on input.

Then steal whatever pattern looks useful and adapt it.

## Common questions

**Can I play sound?**

Yes. `pygame.mixer` (or `simpleaudio`) is fine if you ship the .wav files
inside your zip. Document audio dependencies in your submission email.

**Can I render images / sprites?**

The floor is 16x33 pixels, so "images" are bitmaps you encode in code (see
`stepmatrix.glyphs` for the pattern). If you really need a sprite sheet,
ship a JSON of pixel arrays. Don't pull in Pillow or similar — the
installation machine doesn't have it.

**Can I save high scores?**

Yes, into `data/<your_game_name>/highscores.json`. The folder is the only
place you may write to. Read with `json.load` only — never `pickle`.

**Can I detect a single player vs multi-player?**

Not from input alone. Tiles don't identify who is stepping. If your game
needs a fixed player count, ask the player(s) to pick it via an on-floor
numpad (see `example_chase.py` is single-player; the real engine's
floor-is-lava reads the count from a 1..8 numpad if you want a pattern).

**Can I do per-player sectors?**

Yes — set `PER_PLAYER_SECTOR = True` and the host will hand you
`PlayerSlot` objects in `on_enter()` with each player's `(col, row)` origin
and `(w, h)` sector size. Most simple games don't need this.

**What if my game crashes?**

`update()` and `render()` exceptions are caught by the host and printed to
the console, then the next tick fires. The game is not killed. Don't rely
on this — fix the bug. But also don't be surprised that one bad frame
doesn't end the world.

## Where to go next

- Read [API_REFERENCE.md](API_REFERENCE.md) for the full type signatures.
- Read [HARDWARE.md](HARDWARE.md) for the physical layout, viewing angle,
  and what the mirror cannot simulate.
- Read [SUBMITTING_YOUR_GAME.md](SUBMITTING_YOUR_GAME.md) when you're ready
  to ship.
