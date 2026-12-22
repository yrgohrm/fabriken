"""Fabriken – en liten fabrikssimulator för att lära sig programmera i Python.

    from fabriken import start_level, wait

    level = start_level("1-1")
    level.green_lamp.on()
"""

import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

__version__ = "0.12.1"

from .export import export_progress  # noqa: E402
from .levelmap import show_map  # noqa: E402
from .runner import run_plc, start_level, wait  # noqa: E402

__all__ = ["start_level", "wait", "run_plc", "show_map", "export_progress", "__version__"]
