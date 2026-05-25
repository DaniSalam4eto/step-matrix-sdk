"""Tetris — classic falling-block puzzle, controlled by on-floor jump pads.

The top portion of the floor is the playfield (10 cols wide x 25 rows tall).
The bottom five rows are split into four jump pads: LEFT, ROTATE, DROP,
RIGHT. Step on a pad to act on the falling piece. Hold LEFT or RIGHT to
auto-repeat the move. Clear lines for points; reach 1000 to win. If the
stack reaches the top, the round ends.

Layout (col, row), looking at the floor in code coordinates:

    rows  0..24   playfield (10 wide, centered between walls)
    rows 25       bottom shelf
    row  26       gap
    rows 27..32   four jump pads, each 4 cols wide

    cols  0..3    LEFT pad        (blue)
    cols  4..7    ROTATE pad      (purple)
    cols  8..11   DROP pad        (orange)
    cols 12..15   RIGHT pad       (green)
"""
from __future__ import annotations

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext, RoundResult
from stepmatrix.input import InputState
from stepmatrix.platforms.base import DisplayBackend


# ── Playfield layout ───────────────────────────────────────────────────────
PF_COL_MIN = 3
PF_COL_MAX = 12      # inclusive; 10 columns wide
PF_ROW_MIN = 0
PF_ROW_MAX = 24      # inclusive; 25 rows tall
PF_W = PF_COL_MAX - PF_COL_MIN + 1
PF_H = PF_ROW_MAX - PF_ROW_MIN + 1

WALL_LEFT_COL = PF_COL_MIN - 1     # 2
WALL_RIGHT_COL = PF_COL_MAX + 1    # 13
WALL_BOTTOM_ROW = PF_ROW_MAX + 1   # 25

# ── Jump-pad layout ────────────────────────────────────────────────────────
CTRL_ROW_MIN = 27
CTRL_ROW_MAX = 32

ZONE_LEFT = (0, 3)
ZONE_ROT = (4, 7)
ZONE_DROP = (8, 11)
ZONE_RIGHT = (12, 15)


class Tetris(Game):

    NAME = "Tetris"
    SUBTITLE = "Jump LEFT / ROT / DROP / RIGHT to steer the piece"
    SELECTOR_COLOR = (0, 220, 240)
    PLAYERS_PER_ROUND = 1
    SUPPORTS_TOURNAMENT = True
    PER_PLAYER_SECTOR = False

    def __init__(self, ctx: GameContext) -> None:
        super().__init__(ctx)
        self._done = False

    def update(self, dt: float, inp: InputState) -> None:
        pass

    def render(self, fb: Framebuffer) -> None:
        fb.clear()

    def render_tv(self, surface: DisplayBackend) -> None:
        w, h = surface.size()
        surface.fill((6, 8, 18))
        surface.draw_text(
            "TETRIS",
            (w // 2, h // 2),
            color=(0, 220, 240),
            size=max(36, h // 10),
            center=True,
        )

    def on_exit(self) -> RoundResult:
        return RoundResult()

    @property
    def finished(self) -> bool:
        return self._done
