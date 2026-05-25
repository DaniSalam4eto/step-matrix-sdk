"""Framebuffer — the only output target a Game writes to.

A Framebuffer is a 16 x 33 grid of (r, g, b) tuples. You never talk to the
floor or to a window directly: write pixels here in your ``Game.render()``
and the SDK takes care of getting them on screen (and, on the real
installation, on the floor).

Coordinates
-----------
- ``col`` is 0..COLS-1 along the floor's short axis
- ``row`` is 0..ROWS-1 along the floor's long axis
- ``set(col, row, color)`` paints one tile

Bounds-checks are silent: writes outside the grid are dropped, not raised.
This keeps render code readable when you do procedural math on coordinates.
"""
from __future__ import annotations

from typing import Iterator, Tuple

from stepmatrix import config

Color = Tuple[int, int, int]


class Framebuffer:
    __slots__ = ("cols", "rows", "_buf")

    def __init__(self, cols: int = config.COLS, rows: int = config.ROWS) -> None:
        self.cols = cols
        self.rows = rows
        self._buf: list[list[Color]] = [
            [config.BLACK] * cols for _ in range(rows)
        ]

    def clear(self) -> None:
        for r in range(self.rows):
            row = self._buf[r]
            for c in range(self.cols):
                row[c] = config.BLACK

    def fill(self, color: Color) -> None:
        for r in range(self.rows):
            row = self._buf[r]
            for c in range(self.cols):
                row[c] = color

    def set(self, col: int, row: int, color: Color) -> None:
        if 0 <= col < self.cols and 0 <= row < self.rows:
            self._buf[row][col] = color

    def get(self, col: int, row: int) -> Color:
        return self._buf[row][col]

    def iter_pixels(self) -> Iterator[Tuple[int, int, Color]]:
        for r in range(self.rows):
            row = self._buf[r]
            for c in range(self.cols):
                yield c, r, row[c]

    def apply_brightness(self, factor: float) -> "Framebuffer":
        if factor >= 0.999:
            return self
        out = Framebuffer(self.cols, self.rows)
        f = max(0.0, min(1.0, factor))
        for r in range(self.rows):
            src = self._buf[r]
            dst = out._buf[r]
            for c in range(self.cols):
                cr, cg, cb = src[c]
                dst[c] = (int(cr * f), int(cg * f), int(cb * f))
        return out

    def blend(self, other: "Framebuffer", alpha: float) -> "Framebuffer":
        """Linear blend toward ``other``: result = self*(1-a) + other*a."""
        a = max(0.0, min(1.0, alpha))
        if a <= 0.001:
            return self
        if a >= 0.999:
            return other
        inv = 1.0 - a
        out = Framebuffer(self.cols, self.rows)
        for r in range(self.rows):
            sa = self._buf[r]
            sb = other._buf[r]
            dst = out._buf[r]
            for c in range(self.cols):
                ar, ag, ab = sa[c]
                br, bg, bb = sb[c]
                dst[c] = (
                    int(ar * inv + br * a),
                    int(ag * inv + bg * a),
                    int(ab * inv + bb * a),
                )
        return out
