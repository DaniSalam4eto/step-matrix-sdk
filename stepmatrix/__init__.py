"""Step Matrix Game SDK — write games for a 16 x 33 LED step-floor.

Public surface — everything you need to write a game::

    from stepmatrix import (
        Game, GameContext, PlayerSlot, RoundResult,
        Framebuffer, InputState,
        config,
    )

The SDK does not include the engine that runs at the real installation. It
includes a faithful mirror-mode runtime so you can develop, test, and
demonstrate your game on any laptop using mouse clicks as foot-steps.
"""
from stepmatrix.framebuffer import Framebuffer
from stepmatrix.input import InputState, InputTracker
from stepmatrix.game import Game, GameContext, PlayerSlot, RoundResult
from stepmatrix import config

__all__ = [
    "Framebuffer",
    "InputState",
    "InputTracker",
    "Game",
    "GameContext",
    "PlayerSlot",
    "RoundResult",
    "config",
]
