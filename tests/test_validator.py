from pathlib import Path

import yaml

from cognexa_mini.content import find_cycle, load_concepts
from scripts.validate_data import check_concepts, check_questions, validate

FIXTURES = Path(__file__).parent / "fixtures"


def test_concept_graph_is_valid():
    assert check_concepts(load_concepts()) == []
    assert len(load_concepts()) == 40


def test_cyclic_fixture_is_rejected_and_cycle_printed():
    errors = validate(FIXTURES / "cyclic", partial=True, run_code=False)
    cycle_errors = [e for e in errors if e.startswith("prerequisite cycle")]
    assert len(cycle_errors) == 1
    for cid in "abc":
        assert cid in cycle_errors[0]


def test_find_cycle_returns_closed_loop():
    cycle = find_cycle(load_concepts(FIXTURES / "cyclic"))
    assert cycle[0] == cycle[-1] and len(cycle) == 4


def test_unknown_id_and_bad_order_detected():
    concepts = {
        "x": {"id": "x", "name": "X", "cluster": "C", "difficulty": 1, "order_index": 2,
              "description": "", "aliases": [], "keywords": [], "related": [],
              "prerequisites": ["ghost"]},
        "y": {"id": "y", "name": "Y", "cluster": "C", "difficulty": 1, "order_index": 1,
              "description": "", "aliases": [], "keywords": [], "related": [],
              "prerequisites": ["x"]},
    }
    errors = check_concepts(concepts)
    assert any("unknown prerequisite id 'ghost'" in e for e in errors)
    assert any("bad order_index" in e for e in errors)


def test_invalid_answer_and_fake_diagnosis_detected(tmp_path):
    (tmp_path / "questions").mkdir()
    q = {"question": "?", "options": ["a", "b"], "answer": "c", "difficulty": 1,
         "explanation": "e", "diagnoses_prereq": "not_a_prereq"}
    (tmp_path / "questions" / "z.yaml").write_text(yaml.safe_dump({"questions": [q] * 4}))
    errors = check_questions("z", {"prerequisites": ["arrays"]}, tmp_path)
    assert any("invalid answer" in e for e in errors)
    assert any("not a real prerequisite" in e for e in errors)


def test_all_data_is_complete_and_valid():
    """Strict mode: every note, question file and the testset exist and pass."""
    assert validate(run_code=False) == []
