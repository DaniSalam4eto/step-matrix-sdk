"""Floor constants exposed to games.

A Step Matrix floor is a 16 x 33 grid of identical touch-tiles. Games address
the grid via (col, row) where ``0 <= col < COLS`` and ``0 <= row < ROWS``.
Every tile is the same: a touch-capacitive RGB-LED panel that reports binary
press/release. There is no per-foot identity, no pressure, no analog value.

Constants here describe the grid you will design your game for. They never
change between installations, so it is safe to import them at module top level.
"""

# ── Floor geometry ──────────────────────────────────────────────────────────
COLS = 16                            # short axis (the floor's width)
ROWS = 33                            # long axis (the floor's length)
TILE_M = 0.33                        # physical edge length of one tile, metres
WORLD_W_M = COLS * TILE_M            # 5.28 m
WORLD_D_M = ROWS * TILE_M            # 10.89 m

# ── Engine pacing (mirror mode) ─────────────────────────────────────────────
# These are the defaults the Mirror platform uses. The real engine pushes
# pixels much faster, but a game's behaviour MUST NOT depend on framerate —
# always integrate using the ``dt`` parameter handed to ``update()``.
TARGET_FPS = 30
MIRROR_REFRESH_MS = 33

# ── Colour constants (free to use, no special meaning) ──────────────────────
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
