"""ExampleChase — step on the lit tile before it moves.

A single bright tile lights up. Step on it to score; it teleports to a
random new spot and the cycle repeats. Tile speeds up the longer you play.
30 seconds, then it ends.

Two-file footprint: this and nothing else. Read top-to-bottom to see the
shape of a small finished game.
"""
from __future__ import annotations

import random
import time
from typing import Optional, Tuple

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext, RoundResult
from stepmatrix.input import InputState
from stepmatrix.platforms.base import DisplayBackend


GAME_LENGTH_S = 30.0
START_HOLD_S = 1.6      # seconds the tile sits before auto-jumping
MIN_HOLD_S = 0.5        # speed cap


class ExampleChase(Game):

    NAME = "Chase"
    SUBTITLE = "Step on the bright tile before it jumps"
    SELECTOR_COLOR = (255, 200, 60)
    PLAYERS_PER_ROUND = 1
    SUPPORTS_TOURNAMENT = True
    PER_PLAYER_SECTOR = False

    def __init__(self, ctx: GameContext) -> None:
        super().__init__(ctx)
        self._rng = random.Random()
        self._score = 0
        self._t = 0.0
        self._target: Tuple[int, int] = self._pick_target(None)
        self._target_age = 0.0
        self._hold_s = START_HOLD_S
        self._done = False

    def _pick_target(self, away_from: Optional[Tuple[int, int]]) -> Tuple[int, int]:
        while True:
            c = self._rng.randrange(self.ctx.cols)
            r = self._rng.randrange(self.ctx.rows)
            if (c, r) != away_from:
                return (c, r)

    def update(self, dt: float, inp: InputState) -> None:
        self._t += dt
        self._target_age += dt

        if self._t >= GAME_LENGTH_S:
            self._done = True
            return

        # Scoring: stepping on the target counts as a hit.
        if self._target in inp.entered:
            self._score += 1
            self._target = self._pick_target(self._target)
            self._target_age = 0.0
            # Speed up by 8% per hit, clamped.
            self._hold_s = max(MIN_HOLD_S, self._hold_s * 0.92)
            return

        # Auto-jump if not hit within the hold window.
        if self._target_age >= self._hold_s:
            self._target = self._pick_target(self._target)
            self._target_age = 0.0

    def render(self, fb: Framebuffer) -> None:
        fb.clear()
        # Pulse the target so it reads even when colour-adapted.
        age_frac = min(1.0, self._target_age / max(0.001, self._hold_s))
        pulse = 0.55 + 0.45 * abs(0.5 - (age_frac % 1.0)) * 2
        col, row = self._target
        bright = (
            int(255 * pulse),
            int(180 * pulse * (1.0 - 0.6 * age_frac)),
            int(40 * pulse),
        )
        fb.set(col, row, bright)

    def render_tv(self, surface: DisplayBackend) -> None:
        w, h = surface.size()
        surface.fill((10, 6, 16))
        remaining = max(0.0, GAME_LENGTH_S - self._t)
        surface.draw_text("CHASE", (w // 2, int(h * 0.10)),
                          color=(255, 200, 60),
                          size=max(28, h // 14), center=True)
        surface.draw_text(f"Score   {self._score}", (w // 2, int(h * 0.40)),
                          color=(220, 220, 220),
                          size=max(56, h // 7), center=True)
        surface.draw_text(f"{remaining:0.1f}s left", (w // 2, int(h * 0.70)),
                          color=(180, 180, 200),
                          size=max(18, h // 26), center=True)

    def on_exit(self) -> RoundResult:
        return RoundResult(scores={1: self._score}, duration_s=self._t)

    @property
    def finished(self) -> bool:
        return self._done
