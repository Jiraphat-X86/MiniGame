"""API routes + page handler for the Number Calculation Blitz game.

Kept entirely inside the game package so it can be mounted independently by the
main server (see ``app.py``) without coupling to any other game.
"""

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from . import logic
from . import metadata

router = APIRouter()

# This game's own templates directory (self-contained).
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

# ---------------------------------------------------------------------------
# In-memory question store. A real deployment would use a shared cache/db, but
# an in-process dict (guarded by a lock + TTL) is plenty for a demo and keeps
# the server stateless between questions. Correct answers are NEVER sent to the
# client until the question is answered or timed out.
# ---------------------------------------------------------------------------
_questions = {}
_lock = threading.Lock()
_QUESTION_TTL = 120  # seconds a question stays answerable


def _purge_expired_locked():
    now = time.time()
    for qid in [k for k, v in _questions.items() if v["expires"] < now]:
        _questions.pop(qid, None)


class QuestionRequest(BaseModel):
    stars: int


class AnswerRequest(BaseModel):
    question_id: str
    # ``None`` means the client timed out and just wants the reveal.
    answer: Optional[int] = None


@router.get("/games/number-calc/", response_class=HTMLResponse)
def game_page(request: Request):
    """Serve the game's HTML UI."""
    config = {
        "route_prefix": metadata.METADATA["route_prefix"],
        "stars_min": metadata.METADATA["stars_min"],
        "stars_max": metadata.METADATA["stars_max"],
        "difficulties": {
            str(level): {
                "time_limit": cfg["time_limit"],
                "label": cfg["label"],
                "description": cfg["description"],
            }
            for level, cfg in logic.DIFFICULTIES.items()
        },
        "round_questions": metadata.ROUND_QUESTIONS,
        "starting_lives": metadata.STARTING_LIVES,
    }
    return templates.TemplateResponse(
        request,
        "game.html",
        {
            "game": metadata.METADATA,
            "config_json": json.dumps(config),
        },
    )


@router.post("/games/number-calc/api/question")
def new_question(payload: QuestionRequest):
    """Generate a fresh question for the requested difficulty."""
    if payload.stars not in logic.DIFFICULTIES:
        return JSONResponse({"error": "invalid difficulty"}, status_code=400)

    expression, answer = logic.generate_question(payload.stars)
    options = logic.make_options(answer, allow_negative=(payload.stars >= 5))

    qid = uuid.uuid4().hex
    with _lock:
        _purge_expired_locked()
        _questions[qid] = {
            "answer": answer,
            "expression": expression,
            "expires": time.time() + _QUESTION_TTL,
        }

    return {
        "question_id": qid,
        "expression": expression,
        "options": options,
        "time_limit": logic.DIFFICULTIES[payload.stars]["time_limit"],
    }


@router.post("/games/number-calc/api/answer")
def check_answer(payload: AnswerRequest):
    """Validate a submitted answer (or reveal on timeout)."""
    with _lock:
        question = _questions.pop(payload.question_id, None)

    if question is None or question["expires"] < time.time():
        return JSONResponse({"error": "question expired or unknown"}, status_code=410)

    # A ``None`` answer is the client signalling a timeout.
    correct = payload.answer is not None and question["answer"] == payload.answer
    return {
        "correct": correct,
        "correct_answer": question["answer"],
        "expression": question["expression"],
    }
