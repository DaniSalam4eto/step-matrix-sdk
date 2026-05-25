"""The Game contract.

This is the ONLY interface you implement to make a game for the Step Matrix.
Subclass ``Game`` in a file under ``games/``, implement the three required
methods, and the SDK will discover and run it.

A ``Game`` is pure logic: it consumes an ``InputState`` and writes pixels to
a ``Framebuffer``. It never touches the floor, the network, the filesystem,
or the operating system. That separation is what lets the same game file run
in mirror mode on your laptop and unmodified on the real installation.

Minimal example::

    from stepmatrix.game import Game, GameContext
    from stepmatrix.framebuffer import Framebuffer
    from stepmatrix.input import InputState

    class HelloGame(Game):
        NAME = "Hello"
        SUBTITLE = "Step anywhere to colour a tile"

        def __init__(self, ctx: GameContext) -> None:
            super().__init__(ctx)
            self._painted: set[tuple[int, int]] = set()

        def update(self, dt: float, inp: InputState) -> None:
            for tile in inp.entered:
                self._painted.add(tile)

        def render(self, fb: Framebuffer) -> None:
            fb.clear()
            for (col, row) in self._painted:
                fb.set(col, row, (0, 200, 255))

        @property
        def finished(self) -> bool:
            return False
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional, Tuple

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.input import InputState
from stepmatrix.platforms.base import DisplayBackend

Color = Tuple[int, int, int]


class PlayerState(Enum):
    PLAYING = "playing"
    ELIMINATED = "eliminated"
    WON = "won"


@dataclass
class PlayerSlot:
    """Per-player state in a multi-player game.

    The SDK does not assign sectors automatically; this dataclass is here for
    games that choose to split the floor into per-player regions. Single-
    player games can ignore it entirely.
    """
    id: int                                # 1-indexed player number
    sector_origin: Tuple[int, int]         # (col, row) of sector top-left
    sector_size: Tuple[int, int]           # (width_cols, height_rows)
    lives: int = 3
    score: int = 0
    state: PlayerState = PlayerState.PLAYING

    @property
    def cols_range(self) -> range:
        col0 = self.sector_origin[0]
        return range(col0, col0 + self.sector_size[0])

    @property
    def rows_range(self) -> range:
        row0 = self.sector_origin[1]
        return range(row0, row0 + self.sector_size[1])

    def contains(self, col: int, row: int) -> bool:
        return col in self.cols_range and row in self.rows_range


@dataclass
class RoundResult:
    """Returned by ``Game.on_exit()``. Optional — only useful for tournament
    games that report a winner; ignore for single-player games."""
    winner: Optional[PlayerSlot] = None
    scores: dict[int, int] = field(default_factory=dict)
    duration_s: float = 0.0


@dataclass
class GameContext:
    """Container handed to each Game on construction.

    Right now this is just the grid dimensions, but the contract may grow.
    Always read floor size from ``ctx.cols`` / ``ctx.rows`` rather than from
    ``stepmatrix.config`` directly, so a future installation with different
    geometry would not break your game.
    """
    cols: int
    rows: int


class Game(ABC):
    """Inherit from this to implement a game.

    The metadata attributes (``NAME``, ``SUBTITLE``, ``SELECTOR_COLOR``, ...)
    are read by the host BEFORE your ``__init__`` runs, so they must be
    class-level constants.

    Lifecycle:
        1. The host calls ``Game(ctx)`` to construct your instance.
        2. The host calls ``on_enter()`` once.
        3. The host calls ``update(dt, inp)`` + ``render(fb)`` every tick
           until ``finished`` returns True.
        4. The host calls ``on_exit()`` once and reads the returned
           ``RoundResult``.
    """

    # ── class-level metadata (read without instantiating the game) ──────────
    NAME: str = "Untitled"
    SUBTITLE: str = ""
    SELECTOR_COLOR: Color = (255, 255, 255)
    PLAYERS_PER_ROUND: int = 1
    SUPPORTS_TOURNAMENT: bool = True
    LIVES_PER_PLAYER: int = 3
    PER_PLAYER_SECTOR: bool = False

    def __init__(self, ctx: GameContext) -> None:
        self.ctx = ctx
        # Set by the host. Games may call ``self.request_baseline()`` on an
        # internal state transition where they want the engine to snapshot
        # 'currently pressed' as ``InputState.baseline`` — for example, when
        # entering a PLAY phase you might want to forgive a player already
        # standing on the start tile.
        self.request_baseline: Callable[[], None] = lambda: None

    # ── lifecycle ────────────────────────────────────────────────────────────
    def on_enter(self, players: Optional[list[PlayerSlot]] = None) -> None:
        """One-time setup when the host activates the game."""

    def on_exit(self) -> RoundResult:
        """Cleanup; return tournament-shaped result. Default: empty result."""
        return RoundResult()

    @abstractmethod
    def update(self, dt: float, inp: InputState) -> None:
        """Advance one frame of game state. ``dt`` is seconds since the last
        tick. ALWAYS integrate motion using ``dt`` — never assume a fixed
        frame rate. The mirror and the real engine run at different speeds.
        """

    @abstractmethod
    def render(self, fb: Framebuffer) -> None:
        """Paint the current frame to ``fb``. The host clears no pixels for
        you between frames — call ``fb.clear()`` yourself if your game does
        not paint every tile each tick.
        """

    def render_tv(self, surface: DisplayBackend) -> None:
        """Optional: paint a secondary display (a TV next to the floor at
        the real installation, a Tkinter panel in mirror mode).

        Use it for player counts, timers, score, instructions — anything
        that needs to read at glance but does not belong on the floor.
        Default does nothing.
        """

    # ── status ───────────────────────────────────────────────────────────────
    @property
    @abstractmethod
    def finished(self) -> bool:
        """When True, the host advances past this game."""

    @property
    def round_winner(self) -> Optional[PlayerSlot]:
        return None
