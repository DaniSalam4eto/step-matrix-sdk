"""Pre-rotated pixel glyphs for floor-rendered text.

The floor is 16 cols x 33 rows and players view it from one of the LONG
sides, not from a short end. Text drawn in the natural "row 0 = top,
col 0 = left" orientation reads ROTATED from the players' perspective.

This module ships glyphs that are already rotated so they read correctly
from the audience's typical viewing side. If a game wants its text to read
from the OTHER long side, it should rotate the glyph itself before stamping.

Each glyph is a list of strings, ``'#'`` = lit tile, ``'.'`` = off.
"""
from __future__ import annotations

from typing import Iterable, List, Tuple

from stepmatrix.framebuffer import Framebuffer


# ── source glyphs (natural reading orientation) ─────────────────────────────
# 5 rows x 3 cols each.
_DIGITS_NATURAL = {
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", "..#", "..#", "..#"],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
}

# Chunky trophy cup at natural orientation — 8 rows x 11 cols.
_CUP_NATURAL = [
    "###########",
    "#.........#",
    "#.........#",
    ".#.......#.",
    "..#######..",
    "....###....",
    "...#####...",
    "..#######..",
]


# Number of CCW 90 deg rotations to apply to every rendered glyph. 3 = 270
# CCW = 90 CW. With ROTATION_CCW=3 the top of each digit points toward the
# floor's RIGHT side (cols = COLS - 1 edge), which suits the most common
# viewer position. Flip to 1 if your audience stands on the opposite side.
ROTATION_CCW = 3


def _rotate_ccw(glyph: List[str]) -> List[str]:
    h = len(glyph)
    w = max(len(row) for row in glyph) if h else 0
    padded = [row.ljust(w, ".") for row in glyph]
    out: List[str] = []
    for new_r in range(w):
        chars = []
        for new_c in range(h):
            chars.append(padded[new_c][w - 1 - new_r])
        out.append("".join(chars))
    return out


def _rotated_n(glyph: List[str], n: int) -> List[str]:
    g = glyph
    for _ in range(n % 4):
        g = _rotate_ccw(g)
    return g


# Pre-rotated copies, built once at import time.
DIGITS = {
    ch: _rotated_n(g, ROTATION_CCW)
    for ch, g in _DIGITS_NATURAL.items()
}
CUP = _rotated_n(_CUP_NATURAL, ROTATION_CCW)


# ── draw helpers ────────────────────────────────────────────────────────────
def glyph_size(glyph: List[str]) -> Tuple[int, int]:
    """Return (height, width) of a glyph in tiles."""
    h = len(glyph)
    w = max(len(row) for row in glyph) if h else 0
    return h, w


def draw_glyph(
    fb: Framebuffer,
    glyph: List[str],
    top: int,
    left: int,
    color: Tuple[int, int, int],
    scale: int = 1,
) -> None:
    """Stamp ``glyph`` at ``(top, left)`` on the framebuffer. ``scale`` blows
    each glyph cell up to a scale x scale tile block."""
    for gy, row in enumerate(glyph):
        for gx, ch in enumerate(row):
            if ch != "#":
                continue
            for dy in range(scale):
                for dx in range(scale):
                    rr = top + gy * scale + dy
                    cc = left + gx * scale + dx
                    if 0 <= rr < fb.rows and 0 <= cc < fb.cols:
                        fb.set(cc, rr, color)


def draw_text_centered(
    fb: Framebuffer,
    text: str,
    color: Tuple[int, int, int],
    scale: int = 1,
    spacing: int = 1,
    y_offset: int = 0,
) -> None:
    """Center a string of digits on the floor at the given scale.

    Because glyphs are pre-rotated, each digit is WIDER (in cols) than it is
    TALL (in rows). Multi-character text stacks along the row axis (the
    floor's long axis), which reads horizontally left-to-right from the
    viewer's perspective.

    ``spacing`` is in glyph-cell rows (multiplied by scale).
    ``y_offset`` shifts the whole block along the row axis after centering.
    """
    glyphs = [DIGITS.get(ch) for ch in text]
    glyphs = [g for g in glyphs if g is not None]
    if not glyphs:
        return
    gh, gw = glyph_size(glyphs[0])
    block_rows = (gh * len(glyphs) + spacing * (len(glyphs) - 1)) * scale
    block_cols = gw * scale
    top = max(0, (fb.rows - block_rows) // 2 + y_offset)
    left = max(0, (fb.cols - block_cols) // 2)
    y = top
    for g in glyphs:
        draw_glyph(fb, g, y, left, color, scale=scale)
        y += (glyph_size(g)[0] + spacing) * scale


def draw_digit_on_lit(
    fb: Framebuffer,
    ch: str,
    top: int,
    left: int,
    off_color: Tuple[int, int, int],
    scale: int = 1,
) -> None:
    """Stamp a digit by painting the glyph's LIT cells in ``off_color``.
    Useful for 'dark digit over bright background' effects: paint your
    background first, then call this to punch the digit through."""
    glyph = DIGITS.get(ch)
    if glyph is None:
        return
    draw_glyph(fb, glyph, top, left, off_color, scale=scale)


DIGIT_CHARS = tuple(DIGITS.keys())


def iter_lit_cells(glyph: List[str]) -> Iterable[Tuple[int, int]]:
    """Yield ``(row, col)`` offsets of every lit cell in the glyph."""
    for gy, row in enumerate(glyph):
        for gx, ch in enumerate(row):
            if ch == "#":
                yield (gy, gx)
