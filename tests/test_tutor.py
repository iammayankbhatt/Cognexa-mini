"""GraphRAG tutor and plain RAG (offline; Neo4j must be running and seeded)."""

import pytest

from cognexa_mini import llm, plain_rag, tutor

CANONICAL = "Why does my recursive function crash with maximum recursion depth exceeded?"


def test_canonical_case_retrieves_call_stack_through_the_graph():
    result = tutor.ask(CANONICAL)
    trace = result["trace"]
    assert trace["mode"] == "offline"
    assert trace["classification_path"] == "offline (no API key)"
    assert trace["matched"][0] == "recursion"
    assert trace["classification"]["intent"] == "debug"
    assert ("call_stack", "PREREQUISITE_OF", "recursion") in trace["edges"]
    assert "call_stack" in trace["weak_prerequisites"]
    assert any(label.startswith("[call_stack/") for label in trace["chunks_used"])
    assert "[[call_stack]]" in result["answer"]


def test_plain_rag_runs_on_the_same_question():
    result = plain_rag.ask(CANONICAL)
    trace = result["trace"]
    assert trace["pipeline"] == "plain_rag" and not trace["declined"]
    assert len(trace["retrieved"]) == plain_rag.TOP_K
    scores = [r["score"] for r in trace["retrieved"]]
    assert scores == sorted(scores, reverse=True)
    assert result["answer"]


@pytest.mark.parametrize("question", ["What is the capital of France?",
                                      "Can you give me a recipe for chocolate cake?"])
def test_off_topic_questions_are_declined(question):
    for pipeline in (tutor, plain_rag):
        result = pipeline.ask(question)
        assert result["trace"]["declined"] is True
        assert result["answer"] == plain_rag.DECLINE
        assert result["trace"]["chunks_used"] == []


def test_mastered_prerequisite_is_not_weak_and_ranks_after_weak_ones():
    trace = tutor.ask(CANONICAL, mastery={"call_stack": 0.9})["trace"]
    assert "call_stack" not in trace["weak_prerequisites"]
    ranked = trace["ranked"]
    assert ranked[0] == "recursion"
    assert ranked.index("functions") < ranked.index("call_stack")  # weak before strong


def test_gather_respects_token_budget_and_labels():
    trace = tutor.ask("Explain the difference between BFS and DFS on a graph")["trace"]
    assert trace["tokens"] <= tutor.TOKEN_BUDGET
    assert all(label.startswith("[") and "/" in label for label in trace["chunks_used"])


def test_traversal_depth_is_at_most_two():
    trace = tutor.ask("How does Dijkstra's algorithm work?")["trace"]
    prereq_ids = {a for a, rel, b in trace["edges"] if rel == "PREREQUISITE_OF"}
    assert "graph_representation" in prereq_ids        # dijkstra <- bfs <- graph_repr (2)
    assert "arrays" not in trace["weak_prerequisites"]  # 3 hops away, beyond depth 2


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("Explain how a priority queue decides which item comes out next", "priority_queue_adt"),
        ("Insert 5 into this binary search tree, where does it go?", "bst"),
        ("Why is my recursive fibonacci so slow?", "recursion"),  # same-concept terms add up
    ],
)
def test_offline_classifier_longest_match_wins(question, expected):
    assert tutor.offline_classify(question)["concepts"][0]["id"] == expected


def _fake_llm(monkeypatch, classify_reply):
    monkeypatch.setattr(llm, "is_live", lambda: True)

    def fake_chat(system, user, json_mode=False, max_tokens=1200):
        return classify_reply if json_mode else "Live answer citing [[recursion]]."

    monkeypatch.setattr(llm, "chat", fake_chat)


def test_invalid_llm_json_falls_back_to_offline_classification(monkeypatch):
    _fake_llm(monkeypatch, "sorry, I cannot produce JSON")
    trace = tutor.ask(CANONICAL)["trace"]
    assert trace["classification_path"].startswith("offline fallback (invalid JSON")
    assert trace["matched"][0] == "recursion"


def test_low_llm_confidence_falls_back_to_offline(monkeypatch):
    _fake_llm(monkeypatch, '{"on_topic": true, "concepts": [{"id": "strings", '
                           '"confidence": 0.2}], "intent": "debug"}')
    trace = tutor.ask(CANONICAL)["trace"]
    assert trace["classification_path"] == "offline fallback (low LLM confidence)"
    assert trace["matched"][0] == "recursion"


def test_confident_llm_classification_is_used(monkeypatch):
    _fake_llm(monkeypatch, '{"on_topic": true, "concepts": [{"id": "recursion", '
                           '"confidence": 0.95}], "intent": "debug"}')
    result = tutor.ask(CANONICAL)
    assert result["trace"]["classification_path"] == "llm"
    assert result["trace"]["mode"] == "live"
    assert result["answer"] == "Live answer citing [[recursion]]."
