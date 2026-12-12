"""MiniGame Platform — main web server + hub (lobby).

Serves the game-selector hub at ``/`` and mounts every registered game from
:mod:`games.registry` cleanly:

    * each game's FastAPI router is included,
    * each game's private static assets are mounted at its ``static_url``.

To run:

    py -3 -m uvicorn app:app --reload

then open http://127.0.0.1:8000/.
"""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from games.registry import GAMES, list_games

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="MiniGame Platform", version="1.0.0")

# Shared hub shell styles/scripts.
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="hub-static")

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Mount each registered game: private static files first, then its router.
for game in GAMES:
    app.mount(
        game.METADATA["static_url"],
        StaticFiles(directory=game.PACKAGE_DIR / "static"),
        name=f"{game.METADATA['id']}-static",
    )
    app.include_router(game.router)


@app.get("/", response_class=HTMLResponse)
def hub(request: Request):
    """Main game-selector hub (lobby)."""
    return templates.TemplateResponse(
        request,
        "hub.html",
        {"games": list_games()},
    )
