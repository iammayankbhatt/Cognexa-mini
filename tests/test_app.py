"""Smoke test: every Streamlit page renders and the main flows run without exceptions."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

TIMEOUT = 180


def app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    return at


def test_tutor_compare_mode_shows_both_answers_and_trace():
    at = app()
    at.text_area(key="question").input(
        "Why does my recursive function crash with maximum recursion depth exceeded?").run()
    at.segmented_control(key="mode").set_value("Compare side by side").run()
    at.button[0].click().run()
    assert not at.exception
    assert [s.value for s in at.subheader] == ["GraphRAG", "Plain RAG"]
    assert any("Offline mode" in i.value for i in at.info)
    assert len(at.get("graphviz_chart")) >= 1
    assert any("call_stack/" in c.value for c in at.code)


def test_tutor_off_topic_is_declined():
    at = app()
    at.text_area(key="question").input("What is the capital of France?").run()
    at.button[0].click().run()
    assert not at.exception
    assert any("I can only help" in m.value for m in at.markdown)


def test_quiz_submission_updates_mastery_then_learning_path_renders():
    at = app()
    at.switch_page("pages/quiz.py").run()
    assert not at.exception
    at.selectbox[0].select("Recursion and Analysis").run()
    at.selectbox[1].select("recursion").run()
    for radio in at.radio:
        radio.set_value(radio.options[-1])
    at.button[0].click().run()   # form submit
    assert not at.exception
    assert "recursion" in at.session_state["mastery"]
    at.switch_page("pages/learning_path.py").run()
    assert not at.exception
    assert len(at.get("graphviz_chart")) == 1


def test_wrong_neo4j_credentials_show_a_targeted_message(monkeypatch):
    """E.g. NEO4J_URI pointing at another project's Neo4j: explain it, don't crash."""
    from cognexa_mini import graph

    monkeypatch.setenv("NEO4J_PASSWORD", "definitely-wrong")
    graph.get_driver.cache_clear()
    try:
        at = AppTest.from_file(APP, default_timeout=TIMEOUT).run()
        assert not at.exception
        assert any("rejected the Cognexa Mini credentials" in e.value for e in at.error)
    finally:
        monkeypatch.undo()
        graph.get_driver.cache_clear()


def test_how_it_works_renders():
    at = app()
    at.switch_page("pages/how_it_works.py").run()
    assert not at.exception
