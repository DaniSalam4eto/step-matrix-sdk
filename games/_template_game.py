"""Template game — copy this file, rename it, and start coding.

The underscore prefix in this filename tells the SDK to SKIP it during
auto-discovery. Your own game file MUST NOT start with an underscore — name
it something like ``my_game.py`` or ``rainbow_chase.py``.

Read the docstrings inside this file from top to bottom — they walk you
through every method you can override and what the SDK guarantees about
calling order.
"""
from __future__ import annotations

from typing import Optional

from stepmatrix.framebuffer import Framebuffer
from stepmatrix.game import Game, GameContext, PlayerSlot, RoundResult
from stepmatrix.input import InputState
from stepmatrix.platforms.base import DisplayBackend


class TemplateGame(Game):
    """One-line description of what your game does."""

    # ── Class-level metadata ────────────────────────────────────────────────
    # Read by the host BEFORE __init__ runs. Must be class attributes,
    # not instance attributes.

    #: Short title shown to operators when picking your game.
    NAME = "Template"

    #: One-line pitch shown under the title.
    SUBTITLE = "A blank template — copy me to start a new game"

    #: RGB tuple. The selector colours your game's tile-block with this.
    SELECTOR_COLOR = (200, 200, 200)

    #: How many players the round assumes are physically present. Use 1 for
    #: free-for-all games that read the count from the floor at runtime.
    PLAYERS_PER_ROUND = 1

    #: True if your game can run as one round of a multi-round tournament.
    #: Set False if it has its own elimination flow.
    SUPPORTS_TOURNAMENT = True

    #: Default lives per player. Tournament logic may override.
    LIVES_PER_PLAYER = 3

    #: True if each player gets a sector of the floor. False = shared floor.
    PER_PLAYER_SECTOR = False

    # ── Construction ────────────────────────────────────────────────────────
    def __init__(self, ctx: GameContext) -> None:
        super().__init__(ctx)
        # ctx.cols and ctx.rows give you the floor size. Always read them
        # from ctx rather than importing stepmatrix.config — same code then
        # works if the host runs on a differently-sized installation.
        self.cols = ctx.cols
        self.rows = ctx.rows

        # Your per-round state goes here.
        self._t = 0.0
        self._done = False

    # ── Lifecycle ───────────────────────────────────────────────────────────
    def on_enter(self, players: Optional[list[PlayerSlot]] = None) -> None:
        """Called once when the host activates your game.

        ``players`` is a list of player slots when the host is a tournament
        runner that assigned sectors. In mirror mode it is None — design
        your game to handle that.
        """
        self._t = 0.0
        self._done = False

    def update(self, dt: float, inp: InputState) -> None:
        """One frame of game logic.

        Args:
            dt: seconds since the last tick. ALWAYS multiply your motion
                rates by dt — never assume a fixed frame rate.
            inp: input snapshot. Read inp.pressed for currently-down tiles,
                 inp.entered for new presses this tick, inp.released for
                 lifts this tick, inp.held_ms[tile] for held durations.
        """
        self._t += dt

        # Example: end the game after 10 seconds.
        if self._t >= 10.0:
            self._done = True

    def render(self, fb: Framebuffer) -> None:
        """Paint the current frame.

        ``fb`` is a fresh ``Framebuffer`` each tick — pixels do NOT persist
        from the previous frame. If you want a clean background, call
        fb.clear() or fb.fill(color) first.
        """
        fb.clear()
        # Paint the center tile cyan to prove the file imports cleanly.
        fb.set(self.cols // 2, self.rows // 2, (0, 200, 255))

    def render_tv(self, surface: DisplayBackend) -> None:
        """Optional: paint the secondary surface (a TV beside the floor).

        Default does nothing. Use ``surface.fill(color)``,
        ``surface.draw_text(text, (x, y), color, size, center=True)``,
        then ``surface.flip()`` at the end.
        """
        w, h = surface.size()
        surface.fill((10, 6, 16))
        surface.draw_text(
            self.NAME,
            (w // 2, h // 2),
            color=(220, 220, 220),
            size=max(28, h // 14),
            center=True,
        )

    def on_exit(self) -> RoundResult:
        """Cleanup; return the round result. The default returns an empty
        result — fine for games that do not feed tournament logic."""
        return RoundResult(duration_s=self._t)

    # ── Status ──────────────────────────────────────────────────────────────
    @property
    def finished(self) -> bool:
        """When True, the host advances past your game."""
        return self._done
