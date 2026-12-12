# 🎮 MiniGame Platform

A lightweight, extensible **web-based mini-game platform** built with **FastAPI**
and a clean HTML/CSS/JS frontend. It ships with a fully playable first game —
**Number Calculation Blitz (4-Option Number Calc)** — and is architected so that
adding a second, third, or Nth game only requires dropping a new folder into
`games/` and adding one line to a registry.

---

## ✨ Features

- **Main Game Hub (Lobby)** at `/` — a responsive, modern card grid that
  auto-discovers every registered game from its metadata descriptor.
- **Self-contained games** — each game lives in its own isolated package with
  its own backend logic, API routes, templates, and static assets.
- **Game #1: Number Calculation Blitz**
  - **1–5 star difficulty** (Very Easy → Expert) with scaled math complexity.
  - **Difficulty-scaled countdown timer** (15s → 12s → 10s → 7s → 5s).
  - **4 multiple-choice options** (1 correct + 3 plausible distractors, shuffled).
  - **Keyboard support** (`1`–`4` to answer, `Enter` to start a round).
  - Tracks **score, streak, best streak, accuracy, and lives** with a round
    summary and "Play Again" / "Back to Hub".

---

## 📁 Project Structure

```
MiniGame/
├── app.py                       # FastAPI server + Main Hub (lobby) at "/"
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── .gitignore
├── templates/
│   └── hub.html                 # Shared hub (lobby) UI
├── static/
│   └── hub.css                  # Shared hub styles
└── games/                       # One folder per game (self-contained)
    ├── __init__.py
    ├── registry.py              # Register games here (hub auto-discovers them)
    └── number_calc/             # Game #1
        ├── __init__.py          # Exposes METADATA, router, PACKAGE_DIR
        ├── metadata.py          # Descriptor + round config (title, icon, stars...)
        ├── logic.py             # Question generators + difficulty/timer config
        ├── routes.py            # Page handler + JSON API endpoints
        ├── templates/
        │   └── game.html        # Game UI
        └── static/
            ├── style.css        # Game styles
            └── game.js          # Game frontend logic
```

### How games are wired together

1. `games/number_calc/__init__.py` exposes three things:
   - `METADATA` — descriptor consumed by the hub card renderer.
   - `router` — the FastAPI `APIRouter` with the game's page + API.
   - `PACKAGE_DIR` — filesystem location used to mount its static assets.
2. `games/registry.py` imports each game and lists it in `GAMES`.
3. `app.py` loops over `GAMES`, mounting each game's static assets and router,
   and passes the metadata list to the hub template.

This keeps every game **isolated and independent** — changing one game can never
break another.

---

## 🚀 Setup & Run

Requires **Python 3.9+** (tested on 3.12).

```bash
# 1. (optional) create a virtual environment
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

# 2. install dependencies
pip install -r requirements.txt

# 3. run the server
uvicorn app:app --reload
# or, on Windows where `python` may be a Store alias:
#   py -3 -m uvicorn app:app --reload
```

Open **http://127.0.0.1:8000/** in your browser.

---

## 🎯 Gameplay — Number Calculation Blitz

1. From the hub, click the **Number Calculation Blitz** card.
2. Choose a difficulty (1–5 ★) and click **Start Round** (or press `Enter`).
3. Each question shows an expression (`12 × 7 = ?`) and **four options**.
   - Click an option, or press `1`–`4`.
4. A **countdown bar** ticks down per question. If it hits zero, the question is
   marked timed-out and the correct answer is shown briefly.
5. A round is **10 questions** with **3 lives**. Lose a life on any wrong or
   timed-out answer; the round ends early if you run out of lives.
6. At the end you get a **summary** (score, correct count, accuracy, best streak)
   with **Play Again** and **Back to Hub**.

### Difficulty & timer mapping (explicit & configurable in `logic.py`)

| Stars | Label      | Time limit | Content                                                                 |
|-------|------------|------------|-------------------------------------------------------------------------|
| 1★    | Very Easy  | 15s        | Simple addition/subtraction, small numbers.                             |
| 2★    | Easy       | 12s        | Larger add/sub + multiplication tables.                                 |
| 3★    | Medium     | 10s        | Mixed `+ − × ÷` (clean division) + two-step expressions.                |
| 4★    | Hard       | 7s         | Parentheses, squares, multi-step arithmetic.                            |
| 5★    | Expert     | 5s         | Chained operations, negative numbers, large ranges, fast mental math.   |

**Scoring:** each correct answer earns `10 + 2 × stars` points, so harder
difficulties are rewarded more.

---

## ➕ Adding a New Game

Adding Game #2 (or #3…) is deliberately friction-free and **never touches
existing games**:

1. **Create a new package** under `games/`, e.g. `games/memory/`:

   ```
   games/memory/
   ├── __init__.py        # exposes METADATA, router, PACKAGE_DIR
   ├── metadata.py        # title, description, icon, star range, routes
   ├── logic.py           # your game's rules (optional)
   ├── routes.py          # page handler + API endpoints
   ├── templates/
   │   └── game.html
   └── static/
       ├── style.css
       └── game.js
   ```

2. **Implement `__init__.py`** to match the contract:

   ```python
   from pathlib import Path
   from .metadata import METADATA
   from .routes import router

   PACKAGE_DIR = Path(__file__).parent
   __all__ = ["METADATA", "router", "PACKAGE_DIR"]
   ```

   Your `metadata.py` `METADATA` should include at least:
   `id`, `title`, `description`, `icon`, `tag`, `stars_min`, `stars_max`,
   `route_prefix`, `static_url`.

3. **Register it** in `games/registry.py`:

   ```python
   from games import number_calc, memory   # <-- import your game
   GAMES = [number_calc, memory]           # <-- append it
   ```

That's it — the hub automatically shows a new card for your game, and its page
and static assets are mounted automatically. Remove the corresponding
`coming-soon` placeholder card from `templates/hub.html` as desired.

---

## 🔌 API Reference (Game #1)

All endpoints live under the `/games/number-calc` prefix.

| Method | Path                              | Body                                      | Description                                  |
|--------|-----------------------------------|-------------------------------------------|----------------------------------------------|
| GET    | `/games/number-calc/`             | —                                         | Serves the game page.                        |
| POST   | `/games/number-calc/api/question` | `{"stars": 3}`                            | Fresh question, 4 options & time limit.      |
| POST   | `/games/number-calc/api/answer`   | `{"question_id": "...", "answer": 42}`    | Validates an answer (or reveals on timeout). |

`/api/question` response:

```json
{
  "question_id": "abc123…",
  "expression": "12 × 7",
  "options": [84, 74, 82, 94],
  "time_limit": 10
}
```

`/api/answer` response:

```json
{ "correct": true, "correct_answer": 84, "expression": "12 × 7" }
```

Correct answers are **never** sent to the client until the question is answered
or timed out.

---

## 🧪 Recommended `.gitignore`

Already included in the repo:

```gitignore
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
env/
.idea/
.vscode/
.DS_Store
.pytest_cache/
.mypy_cache/
.ruff_cache/
dist/
build/
```

---

## 🛠 Tech Stack

- **FastAPI** — async web framework and API routing.
- **Uvicorn** — ASGI server.
- **Jinja2** — server-side templating for the hub and game pages.
- **Vanilla HTML/CSS/JS** — zero-build frontend, no npm required.

---

## 📝 License

Internal project. Add your own license before publishing.
