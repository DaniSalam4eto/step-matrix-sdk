# Hardware specification

You do not need to know any of this to make a game work — the SDK takes
care of input and output for you. Read this if you want to design
something that *uses* the floor's shape rather than fighting it.

## Floor geometry

The floor is a rectangular grid:

```
                       SHORT AXIS (16 columns)
        col 0                                            col 15
        ┌──┬──┬──┬──┬──┬──┬──┬──┬──┬──┬──┬──┬──┬──┬──┬──┐ row 0
        │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
        ├──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┤
        │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
   LONG ├──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┤
   AXIS │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
   (33  ├──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┤
   rows)│  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
        ├──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┤
        │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
        │ ............ 528 hardware-identical tiles ... │
        │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
        ├──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┼──┤
        │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  │
        └──┴──┴──┴──┴──┴──┴──┴──┴──┴──┴──┴──┴──┴──┴──┴──┘ row 32
```

- **16 columns × 33 rows = 528 tiles total.**
- Tile pitch: **0.33 m** (33 cm) per side.
- Floor footprint: **5.28 m × 10.89 m**.

Use `stepmatrix.config.COLS` (16) and `stepmatrix.config.ROWS` (33) in code
— don't hardcode the numbers in your game's body.

## One tile

Every tile is identical: a square panel with an RGB LED and a
capacitive-touch sensor under it. From a game's point of view a tile reports
a binary value: **pressed** or **not pressed**. There is no pressure value,
no weight, no analog reading. Tiles do not identify *who* is stepping — only
*where*. A game cannot tell two players apart based on input alone.

A bare foot, a shoe, and a sneaker all register reliably. Tiles do not need
calibration per player.

## Viewing angle

The floor is rectangular and players walk on it; spectators stand around it.
At the venue the operator's reading position is typically on **one of the two
long sides**, not at a short end. That means text drawn in natural
"left-to-right, top-to-bottom" pixel order reads *rotated 90 degrees* from
the spectators' perspective.

The `stepmatrix.glyphs` module ships pre-rotated digit and trophy glyphs so
your text reads correctly for the default viewing side. If your audience
stands on the opposite long side, you can rotate the glyphs yourself by
flipping the `ROTATION_CCW` constant in `glyphs.py`.

## What a "step" is

The host calls your `Game.update(dt, inp)` at roughly 30 Hz. Within one call:

- `inp.pressed` = the set of `(col, row)` tiles currently down.
- `inp.entered` = tiles that became pressed since the previous tick.
- `inp.released` = tiles that became unpressed since the previous tick.
- `inp.held_ms[tile]` = how many milliseconds `tile` has been continuously
  held.

Use `entered` for one-shot scoring (so a player doesn't score 30 times per
second by standing on a tile). Use `pressed` for "am I currently on a safe
tile?" checks. Use `held_ms` for "hold to confirm" interactions.

## What the SDK does not model

The mirror is faithful for game logic but does not simulate:

- **Visual brightness and colour gamma.** Real LED tiles look different from
  Tkinter rectangles. Test bright colours on the real floor before relying
  on subtle distinctions.
- **Latency.** The real floor has ~30 ms of end-to-end latency between a
  step and the LED responding to it. Don't design games that demand
  millisecond reaction.
- **Multiple feet from one player.** A player standing with two feet
  registers two adjacent tiles. The mirror's mouse can only press one tile
  at a time (or one + sticky for two) — keep this in mind when testing
  multi-step games.
- **Crowd movement noise.** On the real floor people walking past the
  installation occasionally graze tiles. Don't make a game that
  catastrophically fails on a stray single-tick press.

## Brightness considerations

Lighting an LED tile draws current. Lighting *every* tile at full white
draws a lot of current. The general rule:

- Brief flashes at full brightness: fine.
- Sustained full-brightness fills (>2 seconds): avoid.
- Sustained any-colour fills at medium brightness: fine.
- Per-tile dynamic content: fine at any brightness.

If your game's idle state is "all 528 tiles solid white" the operator will
reject the submission. Pick a background tint and animate it.
