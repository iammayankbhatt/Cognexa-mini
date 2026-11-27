"""Rule-based learning-path recommender (pure functions, no I/O).

R1  weak concept W (score < 0.6 after >= 2 answers): walk prerequisite edges backwards (BFS)
    and recommend the deepest unmastered prerequisite whose own prerequisites are all
    mastered -- the "frontier gap".
R2  W is weak but every prerequisite is mastered: review W itself.
R3  next unlocked concept: all prerequisites >= 0.6, itself < 0.75, lowest order_index.
R4  new user (no answers yet): the first concept in topological order.
baseline(): the next concept in fixed order that is not yet >= 0.6 (for comparison).
"""

from __future__ import annotations

from collections import deque

from cognexa_mini.mastery import answers, score

MASTERED = 0.6
STRONG = 0.75
MIN_ANSWERS = 2


def is_mastered(state: dict, cid: str) -> bool:
    return score(state, cid) >= MASTERED


def weak_concepts(concepts: dict, state: dict) -> list[str]:
    """Concepts answered at least twice and still below 0.6, weakest first."""
    weak = [cid for cid in concepts
            if answers(state, cid) >= MIN_ANSWERS and score(state, cid) < MASTERED]
    return sorted(weak, key=lambda cid: (score(state, cid), concepts[cid]["order_index"]))


def ancestors(concepts: dict, start: str) -> tuple[dict[str, int], dict[str, str]]:
    """Backward BFS over prerequisites.

    Returns ({id: distance}, {id: the dependent concept it was reached from}).
    """
    distance, parent = {}, {}
    queue = deque([start])
    seen = {start}
    while queue:
        node = queue.popleft()
        for pre in concepts[node]["prerequisites"]:
            if pre not in seen:
                seen.add(pre)
                distance[pre] = distance.get(node, 0) + 1
                parent[pre] = node
                queue.append(pre)
    return distance, parent


def _path(parent: dict[str, str], gap: str, target: str) -> list[str]:
    """Learning-order path from the gap up to the target concept."""
    path = [gap]
    while path[-1] != target:
        path.append(parent[path[-1]])
    return path


def frontier_gap(concepts: dict, state: dict, weak: str) -> dict:
    """R1 for one weak concept, or R2 if all of its prerequisites are mastered."""
    distance, parent = ancestors(concepts, weak)
    name = concepts[weak]["name"]
    gaps = [cid for cid in distance if not is_mastered(state, cid)
            and all(is_mastered(state, p) for p in concepts[cid]["prerequisites"])]
    if not gaps:
        return {"rule": "R2", "concept_id": weak, "path": [weak],
                "reason": f"Every prerequisite of {name} is mastered, so the gap is "
                          f"{name} itself (score {score(state, weak):.2f}). "
                          "Review it and retake the quiz."}
    gap = max(gaps, key=lambda cid: (distance[cid], -concepts[cid]["order_index"]))
    path = _path(parent, gap, weak)
    return {"rule": "R1", "concept_id": gap, "path": path,
            "reason": f"You are weak on {name} (score {score(state, weak):.2f}). Walking its "
                      f"prerequisites backwards, {concepts[gap]['name']} is the deepest one you "
                      f"have not mastered whose own prerequisites you have. Fix it first: "
                      + " → ".join(concepts[c]["name"] for c in path) + "."}


def next_unlocked(concepts: dict, state: dict) -> dict | None:
    """R3: lowest order_index concept that is unlocked but not yet strong."""
    for cid, c in sorted(concepts.items(), key=lambda kv: kv[1]["order_index"]):
        if score(state, cid) < STRONG and all(is_mastered(state, p) for p in c["prerequisites"]):
            return {"rule": "R3", "concept_id": cid, "path": [*c["prerequisites"], cid],
                    "reason": f"All prerequisites of {c['name']} are mastered and you are not "
                              f"strong in it yet, so it is the next unlocked concept."}
    return None


def recommend(concepts: dict, state: dict) -> list[dict]:
    """Ordered recommendations, most urgent first. Concept ids are not repeated."""
    if not any(entry["answers"] for entry in state.values()):
        first = min(concepts, key=lambda cid: concepts[cid]["order_index"])
        return [{"rule": "R4", "concept_id": first, "path": [first],
                 "reason": f"You have not answered anything yet, so start at the beginning of "
                           f"the topological order: {concepts[first]['name']}."}]
    recs = [frontier_gap(concepts, state, w) for w in weak_concepts(concepts, state)]
    unlocked = next_unlocked(concepts, state)
    if unlocked:
        recs.append(unlocked)
    # Several weak concepts can point at the same gap. Keep one recommendation per concept,
    # preferring R1 (it explains the chain) and, among R1s, the longest path.
    unique: dict[str, dict] = {}
    for rec in recs:
        old = unique.get(rec["concept_id"])
        if old is None or (rec["rule"] == "R1" and (old["rule"] != "R1"
                                                    or len(rec["path"]) > len(old["path"]))):
            unique[rec["concept_id"]] = rec
    return list(unique.values())


def baseline(concepts: dict, state: dict) -> dict | None:
    """Fixed-order baseline: next concept by order_index not yet >= 0.6."""
    for cid, c in sorted(concepts.items(), key=lambda kv: kv[1]["order_index"]):
        if not is_mastered(state, cid):
            return {"rule": "baseline", "concept_id": cid, "path": [cid],
                    "reason": f"Next concept in the fixed course order: {c['name']}."}
    return None
