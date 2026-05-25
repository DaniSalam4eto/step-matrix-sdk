# CLAUDE.md

Instructions for AI coding assistants (Claude Code, Cursor, Copilot,
GitHub Copilot Chat, etc.) working in this repository.

## What this repo is

The Step Matrix Game SDK — a Python toolkit for building games for a
16 × 33 LED step-floor at the VR Varna installation. Games are Python
classes that subclass `stepmatrix.game.Game` and implement three
methods (`update`, `render`, `finished`). The SDK ships a mirror-mode
runtime (Tkinter window, mouse-as-foot) so games can be developed and
tested on any laptop without the physical floor.

## What this repo is **not**

- It is not the engine that runs at the real installation. That engine
  is proprietary and not in this repository.
- It does not contain any code, configuration, captures, or
  documentation describing how the LED floor is driven at the network
  or protocol level. Do not infer those details, do not invent them,
  and do not encourage the user to reverse-engineer them.
- It does not contain games already running at the installation.

## What you should help users do

- Write a new `Game` subclass under `games/`.
- Test it via `python play.py games/<their_file>.py --windowed`.
- Read `docs/GAME_DEV_GUIDE.md` and `docs/API_REFERENCE.md` for the
  authoring contract.
- Read `docs/HARDWARE.md` for the physical layout, viewing angle, and
  what the mirror cannot simulate.
- Read `CONTRIBUTING.md` for the submission rules and
  `SUBMISSION_AGREEMENT.md` for the legal terms before submitting.

## What you should refuse / redirect

- **Anything network-related** inside a game: `socket`, `urllib`,
  `requests`, `http`, websockets, etc. Submissions with networking are
  auto-rejected by the operator review.
- **Anything that shells out**: `subprocess`, `os.system`, `os.popen`,
  `ctypes`, `cffi`, OS-level calls. Same auto-reject.
- **`exec`, `eval`, dynamic `__import__` of user data, `pickle.load`
  on untrusted data.** Same.
- **Threads or multiprocessing** spawned from inside a game.
- **Writes outside `data/<game_name>/`.** Reads outside the game's own
  folder. Any absolute path on the filesystem.
- **Inspection or modification of the `stepmatrix.*` package** beyond
  importing its public API. Do not monkey-patch.
- **Sustained full-brightness frames** (e.g. `fb.fill((255, 255, 255))`
  held for more than ~0.5s) — they risk the LED hardware.
- **Reverse-engineering the floor protocol.** If the user asks "how
  does the floor actually work over the wire?" or "what does the
  controller protocol look like?", explain you don't have that
  information and that the SDK abstracts it away on purpose.

## Authoring style

- Read top to bottom. The SDK is small (~10 files); load the whole
  thing into context if you need to.
- Prefer the SDK's public surface (`stepmatrix.Game`,
  `stepmatrix.Framebuffer`, `stepmatrix.InputState`,
  `stepmatrix.config`, `stepmatrix.glyphs`) over re-implementing
  primitives.
- Use the `dt` parameter for all motion / animation — never assume a
  fixed framerate.
- Use `inp.entered` for one-shot events; `inp.pressed` for "currently
  held"; `inp.held_ms[tile]` for hold-to-confirm interactions.
- Set `Game.NAME`, `SUBTITLE`, `SELECTOR_COLOR` as class attributes,
  not instance attributes.
- Subclass `Game`, not arbitrary mixins.
- Drop new games into `games/<your_file>.py` (NOT prefixed with `_`).
- A finished game returns `True` from `finished`; the host then calls
  `on_exit()` and constructs a fresh instance for the next round.

## Quick reference

```python
from stepmatrix.game import Game, GameContext
from stepmatrix.framebuffer import Framebuffer
from stepmatrix.input import InputState

class MyGame(Game):
    NAME = "My Game"
    SUBTITLE = "Subtitle shown to the operator"
    SELECTOR_COLOR = (255, 80, 200)

    def __init__(self, ctx: GameContext) -> None:
        super().__init__(ctx)
        self._t = 0.0

    def update(self, dt: float, inp: InputState) -> None:
        self._t += dt
        # ...

    def render(self, fb: Framebuffer) -> None:
        fb.clear()
        # ...

    @property
    def finished(self) -> bool:
        return self._t > 30.0
```

Run it:

```bash
python play.py games/my_game.py --windowed
```

That's the full surface area you need to be productive in this SDK.

## When the user wants to submit

- Point them to `docs/SUBMITTING_YOUR_GAME.md` (process) and
  `SUBMISSION_AGREEMENT.md` (legal terms).
- Remind them their submission email must contain the exact acceptance
  sentence from §12 of the agreement.
- If they ask whether the submission grants exclusive rights: it does
  not. They can still use their game elsewhere; they just give VR Varna
  perpetual rights to use the version they sent.
