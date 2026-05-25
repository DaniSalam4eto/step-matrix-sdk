"""GameHost — minimal Game runner for the SDK's mirror mode.

The full installation has a richer engine (an attract loop, a selector
scene, tournament brackets, scene crossfades). The SDK ships only what a
game developer needs to test ONE game on their own machine: construct the
game, tick it, render it, restart it when it finishes.

If you want to compose multiple scenes or test a tournament flow, build
that logic inside your Game's own state machine — the SDK does not provide
scene infrastructure.
"""
from __future__ import annotations

import time
from typing import Type

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext
from stepmatrix.input import InputTracker
from stepmatrix.platforms.base import Platform


class GameHost:
    """Hosts a single Game on a Platform until the window is closed.

    When the game's ``finished`` flips True, the host calls ``on_exit()``
    and immediately constructs a fresh instance of the same class so the
    mirror window stays open for repeated tests.
    """

    def __init__(self, platform: Platform, game_class: Type[Game]) -> None:
        self.platform = platform
        self.game_class = game_class
        self.input_tracker = InputTracker()
        self._game: Game = self._construct()
        self._stopped = False

    def _construct(self) -> Game:
        ctx = GameContext(cols=self.platform.cols, rows=self.platform.rows)
        g = self.game_class(ctx)
        g.request_baseline = self.input_tracker.snapshot_baseline
        return g

    def start(self) -> None:
        self.platform.start()
        self._game.on_enter()

    def stop(self) -> None:
        if self._stopped:
            return
        self._stopped = True
        try:
            self._game.on_exit()
        finally:
            self.platform.stop()

    def tick(self, dt: float) -> None:
        if self._stopped:
            return
        pressed = self.platform.poll_pressed()
        keys = self.platform.poll_keys()
        inp = self.input_tracker.advance(pressed, keys=keys)

        self._game.update(dt, inp)

        if self._game.finished:
            try:
                self._game.on_exit()
            except Exception:
                import traceback
                traceback.print_exc()
            # restart for the next round
            self._game = self._construct()
            self.input_tracker = InputTracker()
            self._game.request_baseline = self.input_tracker.snapshot_baseline
            self._game.on_enter()

        fb = Framebuffer(self.platform.cols, self.platform.rows)
        self._game.render(fb)
        self.platform.flush(fb)

        surface = self.platform.display_window()
        if surface is not None:
            self._game.render_tv(surface)
            surface.flip()

    def run(self) -> None:
        self.start()
        try:
            self.platform.run_main_loop(self.tick)
        finally:
            self.stop()
