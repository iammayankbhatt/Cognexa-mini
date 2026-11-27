"""Quiz page: 4 auto-graded questions per concept; results update session mastery."""

import streamlit as st

from cognexa_mini import mastery, quiz
from cognexa_mini.content import load_questions
from pages.common import CONCEPTS, name, state

st.title("Quiz")
st.caption("Answer four questions. Each answer updates your mastery of the concept; a wrong "
           "answer can also flag a prerequisite that looks weak.")

clusters = list(dict.fromkeys(c["cluster"] for c in CONCEPTS.values()))
col1, col2 = st.columns(2)
cluster = col1.selectbox("Cluster", clusters)
ids = [cid for cid, c in CONCEPTS.items() if c["cluster"] == cluster]
concept_id = col2.selectbox("Concept", ids, format_func=name)

questions = load_questions(concept_id)
before = mastery.score(state(), concept_id)
st.markdown(f"Current mastery of **{name(concept_id)}**: `{before:.2f}` "
            f"({mastery.band(state(), concept_id)})")

with st.form(f"quiz_{concept_id}"):
    chosen = []
    for i, q in enumerate(questions, 1):
        chosen.append(st.radio(f"**Q{i}.** {q['question']}  ·  difficulty {q['difficulty']}",
                               q["options"], index=None, key=f"{concept_id}_{i}"))
    submitted = st.form_submit_button("Submit answers", type="primary")

if submitted:
    result = quiz.grade_quiz(concept_id, chosen)
    session = state()
    for r in result["results"]:
        session = mastery.update(session, concept_id, r["correct"], r["difficulty"],
                                 r["diagnoses_prereq"])
    st.session_state["mastery"] = session
    st.session_state["last_quiz"] = {**result, "before": before,
                                     "after": mastery.score(session, concept_id)}

last = st.session_state.get("last_quiz")
if last and last["concept_id"] == concept_id:
    st.divider()
    c1, c2 = st.columns(2)
    c1.metric("Score", f"{last['score']} / {last['total']}")
    c2.metric("Mastery", f"{last['after']:.2f}", f"{last['after'] - last['before']:+.2f}")
    for i, r in enumerate(last["results"], 1):
        icon = ":material/check_circle:" if r["correct"] else ":material/cancel:"
        with st.container(border=True):
            st.markdown(f"{icon} **Q{i}.** {r['question']}")
            if not r["correct"]:
                st.markdown(f"Your answer: {r['chosen'] or '—'} · correct: **{r['answer']}**")
            st.caption(r["explanation"])
    if last["weak_prerequisites"]:
        st.warning("Detected weak prerequisite(s): " + ", ".join(
            f"**{name(p)}**" for p in last["weak_prerequisites"])
            + ". Their mastery was lowered slightly; see the Learning path page.")
