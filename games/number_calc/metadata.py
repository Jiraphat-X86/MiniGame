"""Metadata descriptor + round config for the Number Calculation Blitz game.

The Main Hub (:mod:`games.registry` -> ``app.py``) reads ``METADATA`` to render
the game card automatically, so adding this game to the lobby required nothing
more than importing it in the registry.
"""

# How many questions make up a single round.
ROUND_QUESTIONS = 10

# How many wrong / timed-out answers are allowed before the round ends.
STARTING_LIVES = 3

# Game descriptor consumed by the hub card renderer.
METADATA = {
    # Stable, URL-safe slug used for routes and static mounting.
    "id": "number-calc",
    "title": "Number Calculation Blitz",
    "short_title": "4-Option Number Calc",
    "description": (
        "Race the countdown solving arithmetic questions. Four choices, one "
        "answer — how long can you keep your streak alive?"
    ),
    # Emoji used as the card icon/tag on the hub.
    "icon": "🔢",
    "tag": "Math",
    # Supported difficulty range (1 to 5 stars).
    "stars_min": 1,
    "stars_max": 5,
    # Where this game's page lives and where its private static files are served.
    "route_prefix": "/games/number-calc",
    "static_url": "/games/number-calc/static",
}
