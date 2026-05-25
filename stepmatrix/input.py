"""InputState + InputTracker — what your Game sees each tick.

Your ``Game.update(dt, inp)`` is handed a fresh ``InputState`` every frame.
You never have to track previous-frame state yourself — entered/released
edges and per-tile held durations are computed for you.

Tiles
-----
A tile is a ``(col, row)`` tuple. ``inp.pressed`` is the set of tiles down
right now; ``inp.entered`` and ``inp.released`` are the edges since the
previous tick; ``inp.held_ms`` maps each currently-pressed tile to how long
it has been held in milliseconds.

Baseline
--------
``inp.baseline`` is the set of tiles that were already down when the current
game phase began. Use it when you want to forgive a player who is already
standing on the start tile when your "GO" begins, instead of demanding they
lift and re-step. Most games ignore it.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import FrozenSet, Set, Tuple

Tile = Tuple[int, int]   # (col, row)


@dataclass(frozen=True)
class InputState:
    pressed: FrozenSet[Tile]
    entered: FrozenSet[Tile]
    released: FrozenSet[Tile]
    held_ms: dict[Tile, float] = field(default_factory=dict)
    baseline: FrozenSet[Tile] = frozenset()
    keys: tuple = ()

    @classmethod
    def empty(cls) -> "InputState":
        return cls(
            pressed=frozenset(),
            entered=frozenset(),
            released=frozenset(),
            held_ms={},
            baseline=frozenset(),
            keys=(),
        )


class InputTracker:
    """Stateful adapter: ingest raw 'currently pressed' sets, emit InputState."""

    def __init__(self) -> None:
        self._prev: FrozenSet[Tile] = frozenset()
        self._press_start_ms: dict[Tile, float] = {}
        self._baseline: FrozenSet[Tile] = frozenset()

    def advance(
        self, pressed_now: Set[Tile], *, keys: tuple = ()
    ) -> InputState:
        pressed = frozenset(pressed_now)
        entered = pressed - self._prev
        released = self._prev - pressed

        now_ms = time.monotonic() * 1000.0
        for tile in entered:
            self._press_start_ms[tile] = now_ms
        for tile in released:
            self._press_start_ms.pop(tile, None)

        held_ms: dict[Tile, float] = {
            tile: now_ms - self._press_start_ms.get(tile, now_ms)
            for tile in pressed
        }

        self._prev = pressed
        return InputState(
            pressed=pressed,
            entered=entered,
            released=released,
            held_ms=held_ms,
            baseline=self._baseline,
            keys=tuple(keys),
        )

    def snapshot_baseline(self) -> None:
        self._baseline = self._prev

    def clear_baseline(self) -> None:
        self._baseline = frozenset()
