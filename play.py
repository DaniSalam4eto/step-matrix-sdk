"""Run a game in mirror mode.

Usage::

    py play.py                          # auto-pick first game in games/
    py play.py games/example_chase.py   # run a specific game file
    py play.py --game ExampleChase      # run by class name
    py play.py --list                   # list discoverable games
    py play.py --windowed               # 1280x800 window instead of fullscreen

Quit the mirror with Esc.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import pkgutil
import sys
from typing import Dict, Type

from stepmatrix.game import Game


def _load_module_from_path(path: str):
    spec = importlib.util.spec_from_file_location(
        f"_play_loaded_{os.path.basename(path).rstrip('.py')}", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _games_from_module(mod) -> Dict[str, Type[Game]]:
    out: Dict[str, Type[Game]] = {}
    for attr in vars(mod).values():
        if (isinstance(attr, type)
                and issubclass(attr, Game)
                and attr is not Game):
            out[attr.__name__] = attr
    return out


def discover_games_package() -> Dict[str, Type[Game]]:
    """Walk the ``games/`` package, return {ClassName: class} for every
    concrete Game subclass found. Files starting with ``_`` are skipped
    (templates and disabled files)."""
    try:
        import games
    except ImportError:
        return {}
    out: Dict[str, Type[Game]] = {}
    for _finder, name, _ispkg in pkgutil.iter_modules(games.__path__):
        if name.startswith("_"):
            continue
        try:
            mod = importlib.import_module(f"games.{name}")
        except Exception as e:
            print(f"[warn] failed to import games.{name}: {e}", file=sys.stderr)
            continue
        out.update(_games_from_module(mod))
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Step Matrix SDK — mirror runner")
    parser.add_argument("file", nargs="?", default=None,
                        help="path to a .py file containing your Game subclass")
    parser.add_argument("--game", default=None,
                        help="class name (when more than one Game class is discovered)")
    parser.add_argument("--list", action="store_true",
                        help="list discoverable games and exit")
    parser.add_argument("--windowed", action="store_true",
                        help="open a 1280x800 window instead of fullscreen")
    args = parser.parse_args(argv)

    if args.file:
        if not os.path.isfile(args.file):
            print(f"[error] no such file: {args.file}", file=sys.stderr)
            return 1
        mod = _load_module_from_path(args.file)
        discovered = _games_from_module(mod)
        source = args.file
    else:
        discovered = discover_games_package()
        source = "games/"

    if args.list:
        if not discovered:
            print(f"No Game subclasses found in {source}.")
            return 1
        print(f"Games found in {source}:")
        for name, cls in sorted(discovered.items()):
            print(f"  {name:24s}  {cls.NAME} — {cls.SUBTITLE}")
        return 0

    if not discovered:
        print(f"[error] no Game subclasses found in {source}.", file=sys.stderr)
        print("        Drop a file under games/ that subclasses stepmatrix.game.Game,",
              file=sys.stderr)
        print("        or pass a .py path on the command line.", file=sys.stderr)
        return 1

    if args.game:
        if args.game not in discovered:
            print(f"[error] no Game class named {args.game!r} in {source}.",
                  file=sys.stderr)
            print(f"        Available: {sorted(discovered)}", file=sys.stderr)
            return 1
        game_class = discovered[args.game]
    else:
        # Sort for stable ordering; pick the first.
        game_class = discovered[sorted(discovered)[0]]

    # Lazy imports so --list and --help do not need Tkinter.
    from stepmatrix.engine import GameHost
    from stepmatrix.platforms.mirror import MirrorPlatform

    platform = MirrorPlatform(fullscreen=not args.windowed)
    host = GameHost(platform, game_class)
    print(f"[play] running {game_class.__name__} ({game_class.NAME}) in mirror mode")
    host.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
