import pytest

from cognexa_mini import mastery, quiz
from cognexa_mini.content import load_questions

# ------------------------------------------------------------------ grading
Q = {"question": "q?", "options": ["a", "b"], "answer": "a", "difficulty": 2,
     "explanation": "because", "diagnoses_prereq": "call_stack"}


def test_correct_answer_has_no_diagnosis():
    result = quiz.grade(Q, "a")
    assert result["correct"] and result["diagnoses_prereq"] is None


def test_wrong_answer_reports_diagnosed_prerequisite():
    result = quiz.grade(Q, "b")
    assert not result["correct"]
    assert result["diagnoses_prereq"] == "call_stack"
    assert result["explanation"] == "because" and result["answer"] == "a"


def test_unanswered_question_counts_as_wrong():
    assert quiz.grade(Q, None)["correct"] is False


def test_grade_full_quiz_on_real_data():
    questions = load_questions("recursion")
    all_right = quiz.grade_quiz("recursion", [q["answer"] for q in questions])
    assert (all_right["score"], all_right["total"]) == (4, 4)
    assert all_right["weak_prerequisites"] == []
    all_wrong = quiz.grade_quiz("recursion", [None] * 4)
    assert all_wrong["score"] == 0
    assert all_wrong["weak_prerequisites"] == ["call_stack"]


# ------------------------------------------------------------------ mastery math
@pytest.mark.parametrize(
    ("m", "correct", "difficulty", "expected"),
    [
        (0.0, True, 1, 0.24),   # 0 + 0.3*0.8*(1-0)
        (0.0, True, 2, 0.30),
        (0.0, True, 3, 0.36),
        (0.5, False, 2, 0.35),  # 0.5 + 0.3*1.0*(0-0.5)
        (0.5, False, 3, 0.32),  # 0.5 - 0.36*0.5
        (0.2, False, 1, 0.152),
        (1.0, True, 3, 1.0),
        (0.0, False, 3, 0.0),
    ],
)
def test_update_rule(m, correct, difficulty, expected):
    assert mastery.new_score(m, correct, difficulty) == pytest.approx(expected)


def test_update_counts_answers_and_does_not_mutate_input():
    state = {}
    new = mastery.update(state, "recursion", True, 2)
    assert state == {}
    assert new["recursion"] == {"score": pytest.approx(0.3), "answers": 1}


@pytest.mark.parametrize(("before", "after"), [(0.5, 0.45), (0.02, 0.0), (None, 0.0)])
def test_wrong_answer_lowers_diagnosed_prerequisite(before, after):
    state = {} if before is None else {"call_stack": {"score": before, "answers": 3}}
    new = mastery.update(state, "recursion", False, 2, diagnoses_prereq="call_stack")
    assert new["call_stack"]["score"] == pytest.approx(after)
    assert mastery.answers(new, "call_stack") == (0 if before is None else 3)


def test_correct_answer_never_penalises_prerequisite():
    state = {"call_stack": {"score": 0.5, "answers": 1}}
    new = mastery.update(state, "recursion", True, 2, diagnoses_prereq="call_stack")
    assert new["call_stack"]["score"] == 0.5


@pytest.mark.parametrize(
    ("score", "expected"),
    [(0.0, "weak"), (0.39, "weak"), (0.4, "developing"), (0.75, "developing"),
     (0.76, "strong"), (1.0, "strong")],
)
def test_bands(score, expected):
    assert mastery.band({"x": {"score": score, "answers": 1}}, "x") == expected


def test_unseen_band():
    assert mastery.band({}, "x") == "unseen"
