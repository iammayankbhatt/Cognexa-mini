"""Learning path page: graph-based recommendations next to the fixed-order baseline."""

import streamlit as st

from cognexa_mini import mastery, recommender
from pages.common import CONCEPTS, knowledge_map_dot, legend, name, state

RULE_LABELS = {"R1": "Frontier gap", "R2": "Review", "R3": "Next unlocked", "R4": "Start here",
               "baseline": "Fixed order"}

st.title("Learning path")
session = state()

adaptive, fixed = st.columns(2, gap="large")
with adaptive:
    st.subheader("Adaptive (walks the graph)")
    recs = recommender.recommend(CONCEPTS, session)
    if not recs:
        st.success("Everything is strong. Nothing to recommend.")
    for rec in recs:
        with st.container(border=True):
            st.markdown(f":violet-badge[{rec['rule']} · {RULE_LABELS[rec['rule']]}] "
                        f"**{name(rec['concept_id'])}**")
            st.caption(rec["reason"])
            if len(rec["path"]) > 1:
                st.markdown(" → ".join(name(c) for c in rec["path"]))
with fixed:
    st.subheader("Baseline (fixed course order)")
    base = recommender.baseline(CONCEPTS, session)
    with st.container(border=True):
        if base:
            st.markdown(f":gray-badge[baseline] **{name(base['concept_id'])}**")
            st.caption(base["reason"] + " It ignores which prerequisites you got wrong.")
        else:
            st.success("Every concept is at 0.6 or above.")

st.divider()
st.subheader("Knowledge map")
legend()
st.graphviz_chart(knowledge_map_dot(session), width="stretch")

if session:
    with st.expander("Mastery scores"):
        st.dataframe(
            [{"concept": name(cid), "score": round(mastery.score(session, cid), 2),
              "answers": mastery.answers(session, cid), "band": mastery.band(session, cid)}
             for cid in CONCEPTS if cid in session],
            hide_index=True,
        )
