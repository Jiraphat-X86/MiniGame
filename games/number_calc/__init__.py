"""Number Calculation Blitz — a self-contained mini-game package.

Exposes the three things the registry needs to mount this game:
    * ``METADATA``  : descriptor used to render the hub card.
    * ``router``    : FastAPI router with the page + API endpoints.
    * ``PACKAGE_DIR``: filesystem location (for static asset mounting).
"""

from pathlib import Path

from .metadata import METADATA
from .routes import router

PACKAGE_DIR = Path(__file__).parent

__all__ = ["METADATA", "router", "PACKAGE_DIR"]
