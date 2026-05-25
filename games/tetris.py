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

import random
from typing import List, Optional, Tuple

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext, RoundResult
from stepmatrix.input import InputState
from stepmatrix.platforms.base import DisplayBackend


Color = Tuple[int, int, int]
Cell = Tuple[int, int]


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


# ── Tetromino shapes ───────────────────────────────────────────────────────
# Each piece has four rotation states (Super Rotation System-ish, simplified).
# Each state is a list of (col_offset, row_offset) cells within a 4x4 box.
TETROMINOS: dict[str, dict] = {
    "I": {
        "color": (0, 220, 240),
        "rotations": [
            [(0, 1), (1, 1), (2, 1), (3, 1)],
            [(2, 0), (2, 1), (2, 2), (2, 3)],
            [(0, 2), (1, 2), (2, 2), (3, 2)],
            [(1, 0), (1, 1), (1, 2), (1, 3)],
        ],
    },
    "O": {
        "color": (240, 220, 0),
        "rotations": [[(1, 0), (2, 0), (1, 1), (2, 1)]] * 4,
    },
    "T": {
        "color": (180, 80, 220),
        "rotations": [
            [(0, 1), (1, 1), (2, 1), (1, 0)],
            [(1, 0), (1, 1), (1, 2), (2, 1)],
            [(0, 1), (1, 1), (2, 1), (1, 2)],
            [(1, 0), (1, 1), (1, 2), (0, 1)],
        ],
    },
    "S": {
        "color": (0, 220, 80),
        "rotations": [
            [(1, 0), (2, 0), (0, 1), (1, 1)],
            [(1, 0), (1, 1), (2, 1), (2, 2)],
            [(1, 1), (2, 1), (0, 2), (1, 2)],
            [(0, 0), (0, 1), (1, 1), (1, 2)],
        ],
    },
    "Z": {
        "color": (240, 50, 50),
        "rotations": [
            [(0, 0), (1, 0), (1, 1), (2, 1)],
            [(2, 0), (1, 1), (2, 1), (1, 2)],
            [(0, 1), (1, 1), (1, 2), (2, 2)],
            [(1, 0), (0, 1), (1, 1), (0, 2)],
        ],
    },
    "L": {
        "color": (240, 140, 0),
        "rotations": [
            [(0, 1), (1, 1), (2, 1), (2, 0)],
            [(1, 0), (1, 1), (1, 2), (2, 2)],
            [(0, 2), (0, 1), (1, 1), (2, 1)],
            [(0, 0), (1, 0), (1, 1), (1, 2)],
        ],
    },
    "J": {
        "color": (40, 100, 240),
        "rotations": [
            [(0, 0), (0, 1), (1, 1), (2, 1)],
            [(1, 0), (2, 0), (1, 1), (1, 2)],
            [(0, 1), (1, 1), (2, 1), (2, 2)],
            [(1, 0), (1, 1), (0, 2), (1, 2)],
        ],
    },
}

PIECE_NAMES: tuple[str, ...] = tuple(TETROMINOS.keys())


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
        self._rng = random.Random()
        # Board[row][col] is the locked colour at that cell, or None if empty.
        self._board: List[List[Optional[Color]]] = [
            [None] * PF_W for _ in range(PF_H)
        ]
        self._piece: str = self._random_piece()
        self._next_piece: str = self._random_piece()
        self._piece_rot: int = 0
        self._piece_col: int = PF_W // 2 - 2
        self._piece_row: int = 0

    # ── piece helpers ────────────────────────────────────────────────────
    def _random_piece(self) -> str:
        return self._rng.choice(PIECE_NAMES)

    def _piece_cells(self, name: str, rot: int) -> List[Cell]:
        return TETROMINOS[name]["rotations"][rot % 4]

    def _piece_color(self, name: str) -> Color:
        return TETROMINOS[name]["color"]

    def _spawn_piece(self) -> None:
        """Pull the next piece in, prep a new one. Caller checks collision."""
        self._piece = self._next_piece
        self._next_piece = self._random_piece()
        self._piece_rot = 0
        self._piece_col = PF_W // 2 - 2
        self._piece_row = 0

    def update(self, dt: float, inp: InputState) -> None:
        pass

    def render(self, fb: Framebuffer) -> None:
        fb.clear()
        # Locked cells.
        for r in range(PF_H):
            for c in range(PF_W):
                cell = self._board[r][c]
                if cell is not None:
                    fb.set(PF_COL_MIN + c, PF_ROW_MIN + r, cell)
        # Current falling piece.
        color = self._piece_color(self._piece)
        for (dc, dr) in self._piece_cells(self._piece, self._piece_rot):
            fb.set(PF_COL_MIN + self._piece_col + dc,
                   PF_ROW_MIN + self._piece_row + dr,
                   color)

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
