# Testing locally

The SDK ships a mirror platform that simulates the floor in a Tkinter
window. This document covers what it gets right, what it cannot, and
the techniques that make local iteration fast.

## What the mirror does

`MirrorPlatform` opens a Tkinter window with two panes:

- **Left pane** — the floor: 16 columns × 33 rows of tile rectangles.
- **Right pane** — the secondary display (TV) that your `render_tv()`
  paints to.

It runs the host loop at ~30 Hz (the `MIRROR_REFRESH_MS` constant in
`stepmatrix.config`), calling `tick(dt)` once per frame. Your game's
`update()` and `render()` are called from that tick.

The pressed-tile set is whatever combination of mouse-held and sticky
tiles you have selected. The held tile updates as you drag the mouse;
release lifts it. Shift-click toggles a sticky tile that survives mouse
release.

## What the mirror gets right

- **The Game contract.** The real installation calls your game exactly the
  same way: same `update(dt, inp)` signature, same `render(fb)` signature,
  same `InputState` / `Framebuffer` shape. A game that works in the mirror
  works on the floor without code changes.
- **Coordinate system.** The mirror's `(col, row)` mapping matches the
  real floor exactly. A tile lit at `(5, 10)` in the mirror is the same
  physical tile on the floor.
- **Input edges.** `inp.entered` / `inp.released` are computed the same
  way on both backends. Press the same tile twice in the mirror, you see
  two `entered` ticks.
- **Held durations.** `inp.held_ms` is measured against `time.monotonic()`
  on both backends. The same hold-to-confirm logic works.
- **Brightness scaling.** `Framebuffer.apply_brightness(0.5)` looks
  half-bright in both the mirror and on the floor.
- **Phase baselines.** `request_baseline()` works in the mirror.

## What the mirror cannot

- **Pixel-perfect colour fidelity.** Tkinter rendering on your monitor is
  not what RGB LEDs on a black tile look like in a dim arcade. Test bright
  primary colours on the real floor before relying on subtle hue distinctions.
- **Multi-touch.** A real player stands on two adjacent tiles. The mirror
  has one mouse cursor (plus optional sticky tiles). Plan accordingly:
  test your game with one held + one sticky for the "two feet" scenario.
- **Many players.** Eight people on the floor is a lot of `pressed` tiles.
  You can sticky a handful in the mirror, but a 4-player Floor-is-Lava is
  awkward to playtest solo.
- **Latency.** The real floor adds ~30 ms latency from step to LED. The
  mirror responds in ~10 ms. Don't design games that demand reflex timing
  in the single-tens-of-milliseconds range.
- **Crowd noise.** People walking past the installation occasionally graze
  a tile. Your game should not crash on a stray single-tick press. Throw
  some random `entered` events at it during development to be sure.

## Effective testing techniques

### Run in a window first

Fullscreen mode hides the operator console. Develop with `--windowed` so
you can see exception tracebacks:

```bash
python play.py --windowed games/my_game.py
```

### Use the operator console

Print sparingly to stdout for debugging — the mirror won't suppress your
prints. Just remember to remove them before submitting.

### Stress the input

A game that works for a careful tester sometimes breaks on a child who
mashes tiles. Try:

- Holding 3+ sticky tiles at once.
- Tapping the same tile repeatedly.
- Dragging the cursor diagonally across the floor.
- Pressing during your game's setup/idle phases.
- Clicking right as a state transition fires.

### Stress the time

The real engine starts your game after some setup choreography. Don't
assume "tick 0 = the player is ready". Your first few ticks may have
nothing pressed; later ticks may have things already pressed before you
care to read them.

### Replay-ish testing

Wrap your game's `Random` in a seeded instance:

```python
self.rng = random.Random(self.ctx.seed or 0)
```

Then you can re-run a scenario by passing the same seed. The SDK doesn't
inject seeds yet, but the real engine may; defensive coding now costs
nothing.

### Test the win condition

Make `finished` return True from a debug keystroke for a development build:

```python
def update(self, dt, inp):
    # ... real logic ...
    if "Return" in inp.keys:        # press Enter to instantly end
        self._done = True
```

Strip that before submitting.

## Performance

For 16x33 at 30 fps you have ~33 ms per frame for the entire tick (your
`update` + your `render` + the host's flush to Tk). In practice a sane
game uses 1–3 ms. If you're nearing 10 ms, the floor will start to feel
sluggish.

Profile with:

```python
import time
t0 = time.perf_counter()
self.render(fb)
print(f"render {(time.perf_counter()-t0)*1000:.1f}ms")
```

The two usual culprits are:

1. Calling `fb.get()` in a tight loop and computing per-pixel blends in
   pure Python. Cache, or pre-compute.
2. Re-creating dicts/sets every frame for things that change once a
   second.

If you really need numerics, do them in a startup pre-compute, not in
`render()`.
