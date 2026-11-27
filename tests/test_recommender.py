"""Every recommender rule, on the real 40-concept graph (pure functions, no Neo4j)."""

import pytest

from cognexa_mini.content import load_concepts
from cognexa_mini.recommender import baseline, recommend

CONCEPTS = load_concepts()


def entry(score, answers=4):
    return {"score": score, "answers": answers}


def everything(score):
    return {cid: entry(score) for cid in CONCEPTS}


def test_r4_new_user_starts_at_first_topological_concept():
    recs = recommend(CONCEPTS, {})
    assert [(r["rule"], r["concept_id"]) for r in recs] == [("R4", "variables_memory")]
    assert recs[0]["reason"]


def test_r4_still_applies_when_only_penalties_exist():
    assert recommend(CONCEPTS, {"call_stack": entry(0.0, answers=0)})[0]["rule"] == "R4"


def test_r1_chain_recommends_call_stack():
    """functions -> call_stack -> recursion -> dfs_tree_traversals:
    weak traversal + weak recursion + weak call_stack => call_stack (the frontier gap)."""
    state = everything(0.9)
    state.update(dfs_tree_traversals=entry(0.3), recursion=entry(0.35), call_stack=entry(0.4))
    recs = recommend(CONCEPTS, state)
    first = recs[0]
    assert first["rule"] == "R1"
    assert first["concept_id"] == "call_stack"
    assert recs[0]["path"] == ["call_stack", "recursion", "dfs_tree_traversals"]
    assert "Dfs" not in first["reason"] and "DFS Tree Traversals" in first["reason"]


def test_r1_prefers_deepest_gap():
    state = everything(0.9)
    state.update(recursion=entry(0.2), call_stack=entry(0.1), stack_heap_memory=entry(0.1),
                 pointers_references=entry(0.1))
    # pointers_references (distance 3) is unmastered and its prerequisite is mastered
    rec = next(r for r in recommend(CONCEPTS, state) if r["rule"] == "R1")
    assert rec["concept_id"] == "pointers_references"
    assert rec["path"][-1] in ("recursion", "call_stack")


def test_r1_ignores_concepts_with_fewer_than_two_answers():
    state = everything(0.9)
    state["recursion"] = entry(0.1, answers=1)
    state["call_stack"] = entry(0.1, answers=1)
    assert all(r["rule"] != "R1" for r in recommend(CONCEPTS, state))


def test_r2_all_prerequisites_mastered_reviews_the_weak_concept():
    state = everything(0.9)
    state["recursion"] = entry(0.3)
    recs = recommend(CONCEPTS, state)
    assert (recs[0]["rule"], recs[0]["concept_id"]) == ("R2", "recursion")


def test_r3_next_unlocked_concept():
    state = {cid: entry(0.9) for cid in ["variables_memory", "control_flow", "functions"]}
    recs = recommend(CONCEPTS, state)
    assert (recs[0]["rule"], recs[0]["concept_id"]) == ("R3", "arrays")


def test_r3_skips_strong_concepts_and_locked_ones():
    state = {"variables_memory": entry(0.8), "control_flow": entry(0.65)}
    rec = recommend(CONCEPTS, state)[0]
    # variables_memory is strong; control_flow is unlocked but only developing (< 0.75)
    assert (rec["rule"], rec["concept_id"]) == ("R3", "control_flow")


def test_everything_strong_gives_no_recommendation():
    assert recommend(CONCEPTS, everything(0.95)) == []


def test_recommendations_do_not_repeat_concepts():
    state = everything(0.9)
    state.update(recursion=entry(0.3), dp_fundamentals=entry(0.3), backtracking=entry(0.3))
    ids = [r["concept_id"] for r in recommend(CONCEPTS, state)]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize(
    ("state", "expected"),
    [
        ({}, "variables_memory"),
        ({"variables_memory": entry(0.7)}, "control_flow"),
        ({"variables_memory": entry(0.7), "control_flow": entry(0.5)}, "control_flow"),
    ],
)
def test_baseline_is_next_in_fixed_order(state, expected):
    assert baseline(CONCEPTS, state)["concept_id"] == expected


def test_baseline_ignores_weak_prerequisites_unlike_r1():
    state = everything(0.9)
    state.update(dfs_tree_traversals=entry(0.3), recursion=entry(0.35), call_stack=entry(0.4))
    assert baseline(CONCEPTS, state)["concept_id"] == "call_stack"  # lowest order_index
    assert baseline(CONCEPTS, everything(0.9)) is None
