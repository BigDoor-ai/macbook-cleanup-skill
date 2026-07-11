from __future__ import annotations

import os
import platform
from dataclasses import asdict, dataclass

SUPPORTED = {"Darwin": "macos", "Windows": "windows"}
TEST_OVERRIDE_ENV = "WORKSTATION_CLEANUP_TEST_PLATFORM"


@dataclass(frozen=True)
class PlatformInfo:
    system: str
    adapter: str | None
    release: str
    version: str
    architecture: str
    supported: bool


def detected_system() -> str:
    override = os.environ.get(TEST_OVERRIDE_ENV)
    if override:
        if os.environ.get("WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE") != "1":
            raise RuntimeError(
                f"{TEST_OVERRIDE_ENV} is test-only and requires "
                "WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE=1"
            )
        return override
    return platform.system()


def platform_info() -> PlatformInfo:
    system = detected_system()
    return PlatformInfo(
        system=system,
        adapter=SUPPORTED.get(system),
        release=platform.release(),
        version=platform.version(),
        architecture=platform.machine(),
        supported=system in SUPPORTED,
    )


def platform_info_dict() -> dict[str, object]:
    return asdict(platform_info())
