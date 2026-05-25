"""ExamplePaint — every step paints a tile in a slowly-cycling colour.

Pure sandbox: no win condition, no timer. The colour cycles through the
hue wheel so consecutive steps leave a stripe. C clears, R-click clears.
Useful as a "is the floor wired up?" sanity check.

The game never finishes — quit the mirror with Esc.
"""
from __future__ import annotations

import colorsys
import time
from typing import Dict, Tuple

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext
from stepmatrix.input import InputState


HUE_PERIOD_S = 6.0


class ExamplePaint(Game):

    NAME = "Paint"
    SUBTITLE = "Every step leaves a tile coloured"
    SELECTOR_COLOR = (180, 100, 255)
    SUPPORTS_TOURNAMENT = False

    def __init__(self, ctx: GameContext) -> None:
        super().__init__(ctx)
        self._painted: Dict[Tuple[int, int], Tuple[int, int, int]] = {}
        self._t = 0.0

    def update(self, dt: float, inp: InputState) -> None:
        self._t += dt
        if not inp.entered:
            return
        # Hue depends on wall-clock so steps inside one swipe differ in colour.
        hue = (time.time() / HUE_PERIOD_S) % 1.0
        r, g, b = colorsys.hsv_to_rgb(hue, 0.95, 1.0)
        colour = (int(r * 255), int(g * 255), int(b * 255))
        for tile in inp.entered:
            self._painted[tile] = colour

    def render(self, fb: Framebuffer) -> None:
        fb.clear()
        for (col, row), colour in self._painted.items():
            fb.set(col, row, colour)

    @property
    def finished(self) -> bool:
        return False
