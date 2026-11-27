"""Per-concept mastery in [0, 1], kept only in the Streamlit session.

State shape: {concept_id: {"score": float, "answers": int}}. Unseen concepts are absent.
Update rule for an answer with result r (1 correct, 0 wrong) at difficulty d:
    m <- m + 0.3 * w[d] * (r - m),   w = {1: 0.8, 2: 1.0, 3: 1.2}
A wrong answer that diagnoses a prerequisite also lowers that prerequisite by 0.05.
"""

from __future__ import annotations

LEARNING_RATE = 0.3
DIFFICULTY_WEIGHT = {1: 0.8, 2: 1.0, 3: 1.2}
DIAGNOSIS_PENALTY = 0.05


def score(state: dict, concept_id: str) -> float:
    return state.get(concept_id, {}).get("score", 0.0)


def answers(state: dict, concept_id: str) -> int:
    return state.get(concept_id, {}).get("answers", 0)


def scores(state: dict) -> dict[str, float]:
    """Flat {id: score} view, as used by the tutor."""
    return {cid: entry["score"] for cid, entry in state.items()}


def new_score(m: float, correct: bool, difficulty: int) -> float:
    r = 1.0 if correct else 0.0
    m = m + LEARNING_RATE * DIFFICULTY_WEIGHT[difficulty] * (r - m)
    return min(1.0, max(0.0, m))


def update(state: dict, concept_id: str, correct: bool, difficulty: int,
           diagnoses_prereq: str | None = None) -> dict:
    """Return a new state after one graded answer (the input is not modified)."""
    state = {cid: dict(entry) for cid, entry in state.items()}
    entry = state.setdefault(concept_id, {"score": 0.0, "answers": 0})
    entry["score"] = new_score(entry["score"], correct, difficulty)
    entry["answers"] += 1
    if not correct and diagnoses_prereq:
        pre = state.setdefault(diagnoses_prereq, {"score": 0.0, "answers": 0})
        pre["score"] = max(0.0, pre["score"] - DIAGNOSIS_PENALTY)
    return state


def band(state: dict, concept_id: str) -> str:
    """'unseen', 'weak' (<0.4), 'developing' (0.4-0.75) or 'strong' (>0.75)."""
    if concept_id not in state:
        return "unseen"
    m = state[concept_id]["score"]
    if m < 0.4:
        return "weak"
    return "strong" if m > 0.75 else "developing"
