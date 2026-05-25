"""Platform ABC — the engine talks to exactly this interface.

The SDK ships one concrete Platform: ``MirrorPlatform`` (mouse-click input,
2D canvas preview). The real installation has its own Platform implementation
that talks to the LED floor — that backend lives outside the SDK.

Same Game code runs on both backends. A platform's job is to report the set
of currently-pressed tiles (absolute state — the engine derives edges) and
to flush rendered framebuffers somewhere a human can see them.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Callable, Optional, Set, Tuple

from stepmatrix.framebuffer import Framebuffer


class DisplayBackend(ABC):
    """A secondary surface (e.g. a TV beside the floor). Optional per platform."""

    @abstractmethod
    def size(self) -> Tuple[int, int]: ...

    @abstractmethod
    def fill(self, color: Tuple[int, int, int]) -> None: ...

    @abstractmethod
    def draw_text(
        self,
        text: str,
        pos: Tuple[int, int],
        color: Tuple[int, int, int] = (255, 255, 255),
        size: int = 24,
        center: bool = False,
    ) -> None: ...

    @abstractmethod
    def flip(self) -> None: ...


class Platform(ABC):
    """Engine ↔ output abstraction. Thin by design."""

    cols: int
    rows: int

    @abstractmethod
    def start(self) -> None: ...

    @abstractmethod
    def stop(self) -> None: ...

    @abstractmethod
    def poll_pressed(self) -> Set[Tuple[int, int]]:
        """Return the set of ``(col, row)`` tiles currently pressed.

        ABSOLUTE STATE, not edges. The engine derives entered/released itself
        via ``InputTracker``. Platforms must report ground truth — never
        invent rising edges, never debounce here.
        """

    @abstractmethod
    def poll_motion(self) -> bool:
        """True if a human is detected near the floor. Mirror returns True
        unconditionally; the real backend uses a motion sensor."""

    def poll_keys(self) -> tuple:
        """Return a tuple of keysym strings pressed since the last call.
        Empty on platforms without a keyboard."""
        return ()

    @abstractmethod
    def flush(self, fb: Framebuffer, brightness: float = 1.0) -> None:
        """Push framebuffer to the output. Brightness 0..1 scales every RGB."""

    def display_window(self) -> Optional[DisplayBackend]:
        """Secondary surface, if this platform exposes one."""
        return None

    @abstractmethod
    def run_main_loop(self, on_tick: Callable[[float], None]) -> None:
        """Block until shutdown; call ``on_tick(dt)`` at the platform's pace."""
