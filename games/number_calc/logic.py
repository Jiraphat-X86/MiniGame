"""Question generation for the 4-Option Number Calculation game.

Each difficulty level (1-5 stars) maps to a set of small pure "generator"
functions that return an ``(expression, answer)`` tuple. Expressions are
display strings using friendly symbols (×, ÷, ²); answers are always integers.

Difficulty scaling
------------------
    1★ Very Easy -> single-step add/sub, small numbers
    2★ Easy      -> larger add/sub + multiplication tables
    3★ Medium    -> mixed ops, clean division, two-step expressions
    4★ Hard      -> parentheses, squares, multi-step arithmetic
    5★ Expert    -> chained operations, negatives, large ranges
"""

import random


def _pick(lo, hi):
    """Return a random integer in the inclusive range ``[lo, hi]``."""
    return random.randint(lo, hi)


# ---------------------------------------------------------------------------
# Difficulty metadata — the explicit, configurable countdown mapping lives here.
# Lower stars = more thinking time; higher stars = faster mental math.
# ---------------------------------------------------------------------------
DIFFICULTIES = {
    1: {
        "time_limit": 15,
        "label": "Very Easy",
        "description": "Simple addition & subtraction with small numbers.",
    },
    2: {
        "time_limit": 12,
        "label": "Easy",
        "description": "Larger addition/subtraction & multiplication tables.",
    },
    3: {
        "time_limit": 10,
        "label": "Medium",
        "description": "Mixed operations (+, −, ×, ÷) & two-step expressions.",
    },
    4: {
        "time_limit": 7,
        "label": "Hard",
        "description": "Parentheses, squares & multi-step arithmetic.",
    },
    5: {
        "time_limit": 5,
        "label": "Expert",
        "description": "Chained operations, negatives & fast mental math.",
    },
}


# ---------------------------------------------------------------------------
# Level 1 — simple add/sub with small numbers.
# ---------------------------------------------------------------------------
def _l1_add_sub_small():
    a, b = _pick(1, 20), _pick(1, 20)
    if random.random() < 0.5:
        return f"{a} + {b}", a + b
    a, b = max(a, b), min(a, b)  # keep subtraction non-negative
    return f"{a} - {b}", a - b


# ---------------------------------------------------------------------------
# Level 2 — larger add/sub and multiplication tables.
# ---------------------------------------------------------------------------
def _l2_times_tables():
    a, b = _pick(2, 12), _pick(2, 12)
    return f"{a} × {b}", a * b


def _l2_add_sub_large():
    a, b = _pick(10, 99), _pick(10, 99)
    if random.random() < 0.5:
        return f"{a} + {b}", a + b
    a, b = max(a, b), min(a, b)
    return f"{a} - {b}", a - b


def _l2_big_single():
    a, b = _pick(50, 200), _pick(1, 50)
    if random.random() < 0.5:
        return f"{a} + {b}", a + b
    a, b = max(a, b), min(a, b)
    return f"{a} - {b}", a - b


# ---------------------------------------------------------------------------
# Level 3 — mixed ops, clean division, two-step expressions.
# ---------------------------------------------------------------------------
def _l3_mult():
    a, b = _pick(3, 15), _pick(3, 15)
    return f"{a} × {b}", a * b


def _l3_div():
    # Clean integer division: a = b * q  =>  a ÷ b = q (exact).
    b, q = _pick(2, 12), _pick(2, 12)
    return f"{b * q} ÷ {b}", q


def _l3_add_prod():
    a, b, c = _pick(1, 9), _pick(2, 9), _pick(2, 12)
    return f"{a} + {b} × {c}", a + b * c


def _l3_sub_prod():
    b, c = _pick(2, 9), _pick(2, 12)
    a = b * c + _pick(1, 20)  # ensure a - b*c stays positive
    return f"{a} - {b} × {c}", a - b * c


def _l3_prod_add():
    a, b, c = _pick(2, 12), _pick(2, 12), _pick(1, 20)
    return f"{a} × {b} + {c}", a * b + c


# ---------------------------------------------------------------------------
# Level 4 — parentheses, squares, multi-step arithmetic.
# ---------------------------------------------------------------------------
def _l4_paren_add():
    a, b, c = _pick(2, 15), _pick(2, 15), _pick(2, 12)
    return f"({a} + {b}) × {c}", (a + b) * c


def _l4_paren_sub():
    a, b, c = _pick(10, 30), _pick(1, 9), _pick(2, 12)
    return f"({a} - {b}) × {c}", (a - b) * c


def _l4_square_add():
    a, b = _pick(2, 12), _pick(1, 30)
    return f"{a}² + {b}", a * a + b


def _l4_two_prod():
    a, b, c, d = _pick(2, 12), _pick(2, 12), _pick(2, 12), _pick(2, 12)
    return f"{a} × {b} + {c} × {d}", a * b + c * d


def _l4_prod_sub():
    a, b = _pick(3, 15), _pick(3, 15)
    c = _pick(1, max(1, a * b - 1))
    return f"{a} × {b} - {c}", a * b - c


# ---------------------------------------------------------------------------
# Level 5 — chained operations, negatives, large ranges.
# ---------------------------------------------------------------------------
def _l5_paren_sub():
    a, b, c = _pick(1, 20), _pick(1, 20), _pick(2, 12)
    return f"({a} - {b}) × {c}", (a - b) * c  # may be negative


def _l5_square_diff():
    a, b = _pick(2, 12), _pick(2, 12)
    a, b = max(a, b), min(a, b)
    return f"{a}² - {b}²", a * a - b * b


def _l5_chain():
    a, b, c, d = _pick(2, 15), _pick(2, 15), _pick(2, 12), _pick(1, 15)
    return f"{a} × {b} + {c} - {d}", a * b + c - d


def _l5_addsub_chain():
    a, b, c, d = _pick(10, 60), _pick(1, 30), _pick(1, 30), _pick(1, 30)
    return f"{a} - {b} + {c} - {d}", a - b + c - d


def _l5_neg_single():
    a, b = _pick(1, 40), _pick(1, 40)
    return f"{a} - {b}", a - b  # may be negative


# Map each star level to the list of generators it can draw from.
LEVEL_GENERATORS = {
    1: [_l1_add_sub_small],
    2: [_l2_times_tables, _l2_add_sub_large, _l2_big_single],
    3: [_l3_mult, _l3_div, _l3_add_prod, _l3_sub_prod, _l3_prod_add],
    4: [_l4_paren_add, _l4_paren_sub, _l4_square_add, _l4_two_prod, _l4_prod_sub],
    5: [_l5_paren_sub, _l5_square_diff, _l5_chain, _l5_addsub_chain, _l5_neg_single],
}


def generate_question(stars):
    """Generate a random ``(expression, answer)`` for the given star level."""
    generators = LEVEL_GENERATORS.get(stars)
    if not generators:
        raise ValueError(f"Unknown difficulty level: {stars}")
    return random.choice(generators)()


def make_options(correct, allow_negative=False):
    """Build a shuffled list of exactly 4 distinct integer options.

    Includes the correct answer plus 3 plausible distractors. When
    ``allow_negative`` is False (levels 1-4), negative distractors are rejected
    so every option stays a believable, non-negative candidate.
    """
    options = {correct}
    magnitude = max(1, abs(correct))

    # A spread of fixed offsets, plus magnitude-scaled ones for large answers.
    deltas = [1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 8, -8, 10, -10, 12, -12, 15, -15]
    if magnitude > 20:
        deltas += [
            magnitude // 10, -(magnitude // 10),
            magnitude // 5, -(magnitude // 5),
            magnitude // 4, -(magnitude // 4),
        ]
    random.shuffle(deltas)
    for d in deltas:
        if len(options) >= 4:
            break
        cand = correct + d
        if cand in options:
            continue
        if not allow_negative and cand < 0:
            continue
        options.add(cand)

    # Safety net: walk outward from the answer until we have 4 distinct values.
    offset = 1
    while len(options) < 4:
        for sign in (1, -1):
            cand = correct + sign * offset
            if cand not in options and (allow_negative or cand >= 0):
                options.add(cand)
            if len(options) >= 4:
                break
        offset += 1

    result = list(options)
    random.shuffle(result)
    return result
