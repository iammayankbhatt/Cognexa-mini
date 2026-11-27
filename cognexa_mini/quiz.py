"""Auto-grading for multiple-choice questions."""

from __future__ import annotations

from cognexa_mini.content import load_questions


def grade(question: dict, chosen: str | None) -> dict:
    """Grade one answer. A wrong answer reports the prerequisite it suggests is weak."""
    correct = chosen == question["answer"]
    return {
        "question": question["question"],
        "chosen": chosen,
        "answer": question["answer"],
        "correct": correct,
        "difficulty": question["difficulty"],
        "explanation": question["explanation"],
        "diagnoses_prereq": None if correct else question.get("diagnoses_prereq"),
    }


def grade_quiz(concept_id: str, chosen: list[str | None]) -> dict:
    """Grade all questions of a concept quiz. `chosen` is in question order."""
    questions = load_questions(concept_id)
    results = [grade(q, c) for q, c in zip(questions, chosen, strict=True)]
    diagnosed = list(dict.fromkeys(r["diagnoses_prereq"] for r in results
                                   if r["diagnoses_prereq"]))
    return {
        "concept_id": concept_id,
        "score": sum(r["correct"] for r in results),
        "total": len(results),
        "results": results,
        "weak_prerequisites": diagnosed,
    }
