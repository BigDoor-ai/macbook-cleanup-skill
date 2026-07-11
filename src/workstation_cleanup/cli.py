from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .detection import platform_info_dict
from .router import route


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "detect":
        parser = argparse.ArgumentParser(prog="workstation-cleanup detect")
        parser.add_argument("--json", action="store_true")
        parsed = parser.parse_args(args[1:])
        info = platform_info_dict()
        if parsed.json:
            print(json.dumps(info, indent=2, sort_keys=True))
        else:
            print(f"Operating system: {info['system']}")
            print(f"Adapter: {info['adapter'] or 'unsupported'}")
            print(f"Architecture: {info['architecture']}")
            print(f"Supported: {'yes' if info['supported'] else 'no'}")
        return 0 if info["supported"] else 2
    if args and args[0] in {"--version", "-V"}:
        print(__version__)
        return 0
    return route(args)
