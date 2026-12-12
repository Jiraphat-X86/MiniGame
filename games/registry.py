"""Central game registry.

The Main Hub (``app.py``) iterates :data:`GAMES` to (a) render a card for every
game and (b) mount each game's router + static assets.

Adding a new game is a three-step, no-breakage process:

1. Create a new self-contained package under ``games/`` (e.g. ``games/memory/``)
   that exposes ``METADATA``, ``router`` and ``PACKAGE_DIR`` exactly like
   :mod:`games.number_calc`.
2. Import it below.
3. Append it to the :data:`GAMES` list.

Nothing else changes — existing games keep working untouched.
"""

from games import number_calc

# Order here controls the order cards appear on the hub.
GAMES = [
    number_calc,
    # future_game_2,
    # future_game_3,
]


def list_games():
    """Return the metadata descriptors of all registered games (for the hub)."""
    return [game.METADATA for game in GAMES]
