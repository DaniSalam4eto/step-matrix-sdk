# API reference

Everything the SDK exposes for game authors. Type signatures are condensed
for readability — see the source for exact annotations.

## `stepmatrix.config`

Module-level constants. Import as `from stepmatrix import config`.

| Name              | Type    | Value     | Meaning                              |
|-------------------|---------|-----------|--------------------------------------|
| `COLS`            | int     | 16        | floor width in tiles                 |
| `ROWS`            | int     | 33        | floor length in tiles                |
| `TILE_M`          | float   | 0.33      | physical tile pitch in metres        |
| `WORLD_W_M`       | float   | 5.28      | floor width in metres                |
| `WORLD_D_M`       | float   | 10.89     | floor length in metres               |
| `TARGET_FPS`      | int     | 30        | engine tick rate                     |
| `MIRROR_REFRESH_MS` | int   | 33        | mirror canvas redraw period          |
| `BLACK`/`WHITE`/... | tuple | (r, g, b) | convenience colour constants         |

You may read these. Don't mutate them.

## `stepmatrix.Game`

Abstract base class. Subclass it to make a game.

### Class-level metadata

These must be class attributes (read before `__init__` runs):

```python
NAME: str               = "Untitled"
SUBTITLE: str           = ""
SELECTOR_COLOR: tuple   = (255, 255, 255)
PLAYERS_PER_ROUND: int  = 1
SUPPORTS_TOURNAMENT: bool = True
LIVES_PER_PLAYER: int   = 3
PER_PLAYER_SECTOR: bool = False
```

### Constructor

```python
Game.__init__(ctx: GameContext)
```

Override if you need per-instance state. Always call `super().__init__(ctx)`
first. `ctx.cols` and `ctx.rows` give you the floor size.

### Instance attribute set by the host

```python
self.request_baseline: Callable[[], None]
```

Calling this from your `update()` snapshots the currently-pressed set as
`InputState.baseline` on the next tick. Use when you cross a phase
boundary in your game and want to forgive players already standing on the
first action tile.

### Lifecycle methods

```python
on_enter(players: Optional[list[PlayerSlot]] = None) -> None
on_exit() -> RoundResult
update(dt: float, inp: InputState) -> None        # ABSTRACT
render(fb: Framebuffer) -> None                   # ABSTRACT
render_tv(surface: DisplayBackend) -> None        # default: no-op
```

### Status

```python
@property
finished -> bool                                  # ABSTRACT

@property
round_winner -> Optional[PlayerSlot]              # default: None
```

## `stepmatrix.GameContext`

```python
@dataclass
class GameContext:
    cols: int
    rows: int
```

Handed to your game on construction. Use `ctx.cols` and `ctx.rows` rather
than importing `config.COLS` / `config.ROWS` — same code then works on a
hypothetical future installation with different geometry.

## `stepmatrix.PlayerSlot`

```python
@dataclass
class PlayerSlot:
    id: int
    sector_origin: Tuple[int, int]   # (col, row) of top-left
    sector_size: Tuple[int, int]     # (w, h) in tiles
    lives: int = 3
    score: int = 0
    state: PlayerState               # PLAYING / ELIMINATED / WON

    # convenience accessors
    cols_range -> range
    rows_range -> range
    contains(col, row) -> bool
```

Only relevant when `PER_PLAYER_SECTOR = True`. The host passes the populated
list to your `on_enter()`. Single-player games ignore it.

## `stepmatrix.RoundResult`

```python
@dataclass
class RoundResult:
    winner: Optional[PlayerSlot] = None
    scores: dict[int, int] = {}
    duration_s: float = 0.0
```

Returned by `on_exit()`. Tournament logic at the real installation reads it.

## `stepmatrix.Framebuffer`

A 16x33 grid of (r, g, b) tuples. Handed to your `render()` each tick.

```python
Framebuffer(cols=16, rows=33)

clear() -> None                                  # all black
fill(color: tuple) -> None                       # all one colour
set(col: int, row: int, color: tuple) -> None    # silent if OOB
get(col: int, row: int) -> tuple
iter_pixels() -> Iterator[(col, row, color)]

apply_brightness(factor: float) -> Framebuffer   # returns a scaled COPY
blend(other: Framebuffer, alpha: float) -> Framebuffer  # linear blend
```

Notes:
- `set()` silently drops out-of-bounds writes. Game code stays readable.
- `apply_brightness` and `blend` return new buffers; they do not mutate
  the original.

## `stepmatrix.InputState`

Frozen dataclass handed to your `update()` each tick.

```python
@dataclass(frozen=True)
class InputState:
    pressed: frozenset[(col, row)]
    entered: frozenset[(col, row)]    # since last tick
    released: frozenset[(col, row)]   # since last tick
    held_ms: dict[(col, row), float]  # per currently-pressed tile
    baseline: frozenset[(col, row)]   # at last scene/phase boundary
    keys: tuple[str, ...]             # keysyms (Tk style) since last tick
```

`keys` is "what was typed at the operator's keyboard" — present in mirror
mode and on the real engine's control PC. Most games ignore it. SetupScene
on the real engine uses it for the operator to type player counts.

`InputState.empty()` returns an empty snapshot — handy in tests.

## `stepmatrix.glyphs`

Pre-rotated pixel digits and a trophy cup.

```python
DIGITS: dict[str, list[str]]   # '0'..'9' → glyph
CUP: list[str]
DIGIT_CHARS: tuple[str, ...]

glyph_size(glyph) -> (height, width)
draw_glyph(fb, glyph, top, left, color, scale=1)
draw_text_centered(fb, text, color, scale=1, spacing=1, y_offset=0)
draw_digit_on_lit(fb, ch, top, left, off_color, scale=1)
iter_lit_cells(glyph) -> Iterator[(row, col)]
```

Glyphs are pre-rotated for the default audience side (long edge at the
right of the floor). If your installation uses the other long side, flip
`ROTATION_CCW` in `stepmatrix/glyphs.py` to 1.

## `stepmatrix.platforms.base.DisplayBackend`

The TV-side surface object handed to `Game.render_tv()`.

```python
size() -> (width, height)            # pixels of the TV pane
fill(color)
draw_text(text, (x, y), color=WHITE, size=24, center=False)
flip()                               # call once at the end of render_tv
```

In mirror mode this is a Tk canvas. On the real installation it is the
secondary HDMI output. Same API.

## `stepmatrix.platforms.mirror.MirrorPlatform`

You normally don't construct this yourself — `play.py` does it for you.
If you need to embed mirror mode in your own host:

```python
from stepmatrix.engine import GameHost
from stepmatrix.platforms.mirror import MirrorPlatform

plat = MirrorPlatform(fullscreen=False)
host = GameHost(plat, YourGameClass)
host.run()
```
