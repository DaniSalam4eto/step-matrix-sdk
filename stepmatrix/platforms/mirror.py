"""MirrorPlatform — Tkinter 2D canvas, mouse-as-foot.

Develop and test your game on any laptop. The mirror window draws the
16 x 33 floor as a tall grid of squares; clicking simulates a foot-step.

Controls
--------
- LMB press + hold        = one tile down (where the cursor is)
- LMB drag                = the held tile follows the cursor
- LMB release             = release the held tile
- Shift + click           = toggle a tile STICKY (stays down across release).
                            Useful to simulate "standing here with one foot"
                            while you click around with the other.
- Right-click or C        = clear all held + sticky tiles
- F11                     = toggle fullscreen
- Esc                     = quit

The orange outline on a tile shows while the mouse is holding it; the cyan
outline shows sticky tiles. Outline never bleeds into the rendered pixel
colour — the floor view stays clean.
"""
from __future__ import annotations

import time
import tkinter as tk
from typing import Callable, List, Optional, Set, Tuple

from stepmatrix import config
from stepmatrix.framebuffer import Framebuffer
from stepmatrix.platforms.base import DisplayBackend, Platform


class _TkDisplayBackend(DisplayBackend):
    """Simple correct-not-fast backend: redraws everything each render."""

    def __init__(self, canvas: tk.Canvas, width: int, height: int) -> None:
        self._canvas = canvas
        self._w, self._h = width, height

    def size(self) -> Tuple[int, int]:
        return (self._w, self._h)

    def fill(self, color: Tuple[int, int, int]) -> None:
        self._canvas.delete("all")
        self._canvas.configure(bg=f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}")

    def draw_text(
        self,
        text: str,
        pos: Tuple[int, int],
        color: Tuple[int, int, int] = (255, 255, 255),
        size: int = 24,
        center: bool = False,
    ) -> None:
        hx = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
        self._canvas.create_text(
            pos[0], pos[1],
            text=text,
            fill=hx,
            font=("Segoe UI", size, "bold"),
            anchor="center" if center else "nw",
        )

    def flip(self) -> None:
        pass


class MirrorPlatform(Platform):
    cols = config.COLS
    rows = config.ROWS

    GAP_PX = 1
    PAD_PCT = 0.04
    FLOOR_WIDTH_PCT = 0.35

    def __init__(
        self,
        fullscreen: bool = True,
        with_tv: bool = True,
    ) -> None:
        self._fullscreen = fullscreen
        self._with_tv = with_tv

        self._held: Set[Tuple[int, int]] = set()
        self._sticky: Set[Tuple[int, int]] = set()
        self._pending_keys: list = []
        self.root: Optional[tk.Tk] = None
        self.canvas: Optional[tk.Canvas] = None
        self.tv_canvas: Optional[tk.Canvas] = None
        self._tv_backend: Optional[_TkDisplayBackend] = None

        self.tile_px: int = 32
        self._rects: List[List[Optional[int]]] = []
        self._last_colors: List[List[Optional[Tuple]]] = []

        self._on_tick: Optional[Callable[[float], None]] = None
        self._last_tick_t: float = 0.0
        self._closed: bool = False
        self._started: bool = False

    # ── Platform interface ──────────────────────────────────────────────────
    def start(self) -> None:
        if self._started:
            return
        self._started = True
        self.root = tk.Tk()
        self.root.title("Step Matrix — Mirror")
        self.root.configure(bg="#0a0a14")
        if self._fullscreen:
            self.root.update_idletasks()
            self.root.attributes("-fullscreen", True)
            self.root.update_idletasks()
        else:
            self.root.geometry("1280x800")
        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind("<Escape>", lambda _e: self._on_close())
        self.root.bind("<F11>",    lambda _e: self._toggle_fullscreen())
        self.root.bind("c",        lambda _e: self._clear_pressed())
        self.root.bind("C",        lambda _e: self._clear_pressed())
        self.root.bind("<Key>", self._on_any_key, add="+")

    def poll_keys(self) -> tuple:
        keys = tuple(self._pending_keys)
        self._pending_keys.clear()
        return keys

    def _on_any_key(self, event) -> None:
        ks = event.keysym
        if ks in ("Shift_L", "Shift_R", "Control_L", "Control_R",
                  "Alt_L", "Alt_R", "Caps_Lock", "Num_Lock", "Win_L",
                  "Win_R", "App"):
            return
        self._pending_keys.append(ks)

    def stop(self) -> None:
        self._closed = True
        try:
            if self.root is not None:
                self.root.destroy()
        except Exception:
            pass
        self.root = None
        self.canvas = None

    def poll_pressed(self) -> Set[Tuple[int, int]]:
        return self._held | self._sticky

    def poll_motion(self) -> bool:
        return True

    def flush(self, fb: Framebuffer, brightness: float = 1.0) -> None:
        if self._closed or self.canvas is None:
            return
        scaled = fb.apply_brightness(brightness) if brightness < 0.999 else fb
        canvas = self.canvas
        outline_w = max(2, self.tile_px // 12)
        for c, r, color in scaled.iter_pixels():
            tile = (c, r)
            if tile in self._sticky:
                outline = "#33ddff"
                width = outline_w
            elif tile in self._held:
                outline = "#ffaa00"
                width = outline_w
            else:
                outline = ""
                width = 0
            state_key = (color, outline, width)
            if self._last_colors[r][c] != state_key:
                self._last_colors[r][c] = state_key
                hx = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
                canvas.itemconfig(
                    self._rects[r][c],
                    fill=hx,
                    outline=outline,
                    width=width,
                )

    def display_window(self) -> Optional[DisplayBackend]:
        return self._tv_backend

    def run_main_loop(self, on_tick: Callable[[float], None]) -> None:
        assert self.root is not None, "Call start() before run_main_loop()"
        self._on_tick = on_tick
        self._last_tick_t = time.time()
        self._schedule_tick()
        self.root.mainloop()

    # ── UI construction ─────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        assert self.root is not None

        sw = self.root.winfo_screenwidth() if self._fullscreen else 1280
        sh = self.root.winfo_screenheight() if self._fullscreen else 800
        if not self._fullscreen:
            sw, sh = 1280, 800

        pad = max(16, int(min(sw, sh) * self.PAD_PCT))
        tip_h = max(24, sh // 40)
        avail_h = sh - 2 * pad - tip_h
        avail_w = sw - 2 * pad

        max_tile_by_h = avail_h // self.rows
        max_tile_by_w = int(avail_w * self.FLOOR_WIDTH_PCT) // self.cols
        self.tile_px = max(8, min(max_tile_by_h, max_tile_by_w))
        gap = self.GAP_PX
        floor_w = self.cols * self.tile_px + (self.cols + 1) * gap
        floor_h = self.rows * self.tile_px + (self.rows + 1) * gap

        floor_x = pad
        floor_y = pad + (avail_h - floor_h) // 2

        self.canvas = tk.Canvas(
            self.root,
            width=floor_w, height=floor_h,
            bg="#000000", highlightthickness=1, highlightbackground="#1a1a2e",
        )
        self.canvas.place(x=floor_x, y=floor_y)

        self._rects = [[None] * self.cols for _ in range(self.rows)]
        self._last_colors = [[None] * self.cols for _ in range(self.rows)]
        for r in range(self.rows):
            for c in range(self.cols):
                x0 = gap + c * (self.tile_px + gap)
                y0 = gap + r * (self.tile_px + gap)
                self._rects[r][c] = self.canvas.create_rectangle(
                    x0, y0, x0 + self.tile_px, y0 + self.tile_px,
                    fill="#000000", outline="",
                )

        self.canvas.bind("<ButtonPress-1>",   self._on_press)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<Shift-Button-1>",  self._on_shift_click)
        self.canvas.bind("<Button-3>", lambda _e: self._clear_pressed())

        if self._with_tv:
            tv_x = floor_x + floor_w + pad
            tv_y = pad
            tv_w = sw - tv_x - pad
            tv_h = avail_h
            if tv_w > 200 and tv_h > 200:
                self.tv_canvas = tk.Canvas(
                    self.root,
                    width=tv_w, height=tv_h,
                    bg="#0a0a14", highlightthickness=1,
                    highlightbackground="#1a1a2e",
                )
                self.tv_canvas.place(x=tv_x, y=tv_y)
                self._tv_backend = _TkDisplayBackend(
                    self.tv_canvas, tv_w, tv_h,
                )

        tip = tk.Label(
            self.root,
            text=(
                "L-click + hold = step    Shift+click = sticky    "
                "R-click / C = clear    F11 windowed    Esc quit"
            ),
            fg="#555", bg="#0a0a14",
            font=("Consolas", max(9, sh // 90)),
        )
        tip.place(x=pad, y=sh - tip_h, width=sw - 2 * pad, height=tip_h)

    # ── input handlers ──────────────────────────────────────────────────────
    def _tile_under(self, event: tk.Event) -> Optional[Tuple[int, int]]:
        step = self.tile_px + self.GAP_PX
        c = (event.x - self.GAP_PX) // step
        r = (event.y - self.GAP_PX) // step
        if 0 <= c < self.cols and 0 <= r < self.rows:
            return (int(c), int(r))
        return None

    def _on_press(self, event: tk.Event) -> None:
        tile = self._tile_under(event)
        if tile is not None:
            self._held = {tile}

    def _on_drag(self, event: tk.Event) -> None:
        tile = self._tile_under(event)
        if tile is None:
            return
        if tile not in self._held:
            self._held = {tile}

    def _on_release(self, _event: tk.Event) -> None:
        self._held.clear()

    def _on_shift_click(self, event: tk.Event) -> None:
        tile = self._tile_under(event)
        if tile is None:
            return
        if tile in self._sticky:
            self._sticky.discard(tile)
        else:
            self._sticky.add(tile)

    def _clear_pressed(self) -> None:
        self._held.clear()
        self._sticky.clear()

    def _toggle_fullscreen(self) -> None:
        if self.root is None:
            return
        new = not self.root.attributes("-fullscreen")
        self.root.attributes("-fullscreen", new)

    def _on_close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            if self.root is not None:
                self.root.quit()
        except Exception:
            pass

    def _schedule_tick(self) -> None:
        if self._closed or self.root is None:
            return
        now = time.time()
        dt = now - self._last_tick_t
        self._last_tick_t = now
        try:
            if self._on_tick is not None:
                self._on_tick(dt)
        except Exception:
            import traceback
            traceback.print_exc()
        if not self._closed and self.root is not None:
            self.root.after(config.MIRROR_REFRESH_MS, self._schedule_tick)
