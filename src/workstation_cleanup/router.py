from __future__ import annotations

import sys
from collections.abc import Sequence

from .detection import platform_info


def route(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    info = platform_info()
    if not info.supported:
        print(
            f"Unsupported operating system: {info.system}. "
            "Cleanup execution is available only on macOS and Windows.",
            file=sys.stderr,
        )
        return 2

    old_argv = sys.argv[:]
    try:
        sys.argv = ["workstation-cleanup", *args]
        if info.adapter == "macos":
            from macbook_cleanup.cli import main
        elif info.adapter == "windows":
            from windows_cleanup.cli import main
        else:
            raise RuntimeError(f"No adapter registered for {info.system}")
        return int(main())
    finally:
        sys.argv = old_argv
