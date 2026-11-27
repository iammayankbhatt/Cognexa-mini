"""Cognexa Mini — Streamlit entry point.  Run:  uv run streamlit run app.py"""

import streamlit as st
from neo4j.exceptions import AuthError

from cognexa_mini import graph, mastery
from pages.common import CONCEPTS, mode_banner, state

st.set_page_config(page_title="Cognexa Mini", page_icon=":material/hub:", layout="wide")

pages = st.navigation([
    st.Page("pages/tutor.py", title="Tutor", icon=":material/forum:", default=True),
    st.Page("pages/quiz.py", title="Quiz", icon=":material/quiz:"),
    st.Page("pages/learning_path.py", title="Learning path", icon=":material/route:"),
    st.Page("pages/how_it_works.py", title="How it works", icon=":material/schema:"),
])

with st.sidebar:
    st.markdown("### :violet[Cognexa] Mini")
    st.caption("A knowledge-graph-grounded DSA tutor")
    mode_banner()
    session = state()
    seen = [cid for cid in CONCEPTS if cid in session]
    strong = sum(mastery.band(session, cid) == "strong" for cid in seen)
    st.metric("Concepts practised", f"{len(seen)} / {len(CONCEPTS)}", f"{strong} strong",
              delta_color="off")
    if st.button("Reset session", icon=":material/restart_alt:", width="stretch"):
        st.session_state.clear()
        st.rerun()
    st.caption("Mastery and answers live only in this browser tab.")

try:
    nodes = graph.count_nodes()
except AuthError:  # reached a Neo4j, but not ours (or the password differs)
    st.error(f"Neo4j at `{graph.neo4j_uri()}` rejected the Cognexa Mini credentials. This "
             "usually means `NEO4J_URI` points at a different Neo4j (for example another "
             "project on port 7687). Set `NEO4J_URI=bolt://localhost:7689` in `.env` and "
             "restart the app.")
    st.stop()
except Exception as err:  # Neo4j not running
    st.error(f"Cannot reach Neo4j at `{graph.neo4j_uri()}`: {err}\n\nStart it with "
             "`docker compose up -d` (Cognexa Mini uses `bolt://localhost:7689`).")
    st.stop()
if nodes.get("Chunk", 0) == 0:
    st.warning("The knowledge graph is empty. Run `uv run python scripts/seed_neo4j.py`.")
    st.stop()

pages.run()
