"""Tutor page: ask a question, compare GraphRAG with plain RAG, inspect the retrieval trace."""

import streamlit as st

from cognexa_mini import mastery, plain_rag, tutor
from pages.common import badges, mode_banner, name, state, trace_dot

STARTERS = [
    "Why does my recursive function crash with maximum recursion depth exceeded?",
    "My linked list reversal fails with 'NoneType' object has no attribute 'next'",
    "How does Dijkstra's algorithm find shortest paths?",
    "What is the difference between BFS and DFS?",
]
MODES = ["GraphRAG", "Plain RAG", "Compare side by side"]

st.title("Ask the tutor")
mode_banner()

starter = st.pills("Try a starter question", STARTERS, key="starter")
if starter and st.session_state.get("last_starter") != starter:
    st.session_state["question"] = starter          # fill the box once per click
    st.session_state["last_starter"] = starter

question = st.text_area("Your question", key="question", height=90,
                        placeholder="e.g. Why is my BFS so slow on a big grid?")
mode = st.segmented_control("Retrieval", MODES, default="GraphRAG", key="mode")
ask = st.button("Ask", type="primary", icon=":material/send:", disabled=not question.strip())

if ask:
    scores = mastery.scores(state())
    with st.spinner("Retrieving from the knowledge graph and answering…"):
        results = {}
        if mode in ("GraphRAG", "Compare side by side"):
            results["GraphRAG"] = tutor.ask(question, scores)
        if mode in ("Plain RAG", "Compare side by side"):
            results["Plain RAG"] = plain_rag.ask(question)
    st.session_state["last_answer"] = {"question": question, "results": results}


def show_graphrag(trace: dict) -> None:
    st.markdown(f"**Classification:** `{trace['classification_path']}` · intent "
                f"`{trace['classification']['intent']}` · mode `{trace['mode']}`")
    if trace["declined"]:
        st.caption("The classifier judged the question off-topic, so nothing was retrieved.")
        return
    st.markdown("**Matched concept(s):** " + ", ".join(
        f"{name(c['id'])} ({c['confidence']:.2f})" for c in trace["classification"]["concepts"]))
    weak = trace["weak_prerequisites"]
    st.markdown("**Weak prerequisites (mastery < 0.6 or unseen):** "
                + (", ".join(f":red-badge[{name(w)}]" for w in weak) or "none"))
    st.graphviz_chart(trace_dot(trace))
    st.caption("Violet = matched concept · red = weak prerequisite · arrows = PREREQUISITE_OF "
               "(depth ≤ 2) · dashed = RELATED_TO")
    st.markdown(f"**Chunks used** ({trace['tokens']} of {tutor.TOKEN_BUDGET} token budget):")
    st.code("\n".join(trace["chunks_used"]), language=None)
    if trace.get("llm_error"):
        st.warning(f"Live call failed, fell back to offline: {trace['llm_error']}")


def show_plain(trace: dict) -> None:
    st.markdown(f"**Mode:** `{trace['mode']}` · top-{plain_rag.TOP_K} chunks by cosine "
                "similarity, no graph")
    if trace["declined"]:
        st.caption(f"Best similarity was below {plain_rag.OFF_TOPIC_THRESHOLD}, so the "
                   "question was declined as off-topic.")
    st.dataframe([{"chunk": r["label"], "cosine": r["score"]} for r in trace["retrieved"]],
                 hide_index=True)


def show(label: str, result: dict) -> None:
    st.subheader(label)
    st.markdown(badges(result["answer"]))
    with st.expander("Why this answer?", icon=":material/account_tree:"):
        (show_graphrag if label == "GraphRAG" else show_plain)(result["trace"])


last = st.session_state.get("last_answer")
if last:
    st.divider()
    st.caption(f"Question: {last['question']}")
    items = list(last["results"].items())
    if len(items) == 2:
        for col, (label, result) in zip(st.columns(2, gap="large"), items, strict=True):
            with col:
                show(label, result)
    else:
        show(*items[0])
