"""Small helpers shared by the Streamlit pages: session state, badges and graphviz DOT."""

from __future__ import annotations

import re

import streamlit as st

from cognexa_mini import llm, mastery
from cognexa_mini.content import load_concepts

CONCEPTS = load_concepts()
BAND_COLOURS = {"strong": "#16A34A", "developing": "#D97706", "weak": "#DC2626",
                "unseen": "#2A2545"}
VIOLET, RED, GREY, TEXT = "#7C3AED", "#DC2626", "#2A2545", "#ECEAF5"


def state() -> dict:
    """Mastery state for this browser session (reset when the tab closes)."""
    return st.session_state.setdefault("mastery", {})


def mode_banner() -> None:
    if llm.is_live():
        st.success(f"Live AI (Groq) · model `{llm.model_name()}`", icon=":material/bolt:")
    else:
        st.info("Offline mode · answers are assembled from the course notes "
                "(add GROQ_API_KEY and GROQ_MODEL to .env for live AI)",
                icon=":material/cloud_off:")


def badges(text: str) -> str:
    """Turn [[concept_id]] citations into Streamlit markdown badges."""
    def swap(match: re.Match) -> str:
        cid = match.group(1)
        return f":violet-badge[{CONCEPTS[cid]['name']}]" if cid in CONCEPTS else match.group(0)

    return re.sub(r"\[\[([a-z_]+)\]\]", swap, text)


def name(cid: str) -> str:
    return CONCEPTS[cid]["name"]


def _node(cid: str, fill: str, bold: bool = False) -> str:
    label = name(cid).replace('"', "'")
    pen = ', penwidth=2.5, color="#C4B5FD"' if bold else ', color="#3F3A5A"'
    return (f'  "{cid}" [label="{label}", style="filled,rounded", shape=box, '
            f'fillcolor="{fill}", fontcolor="{TEXT}", fontname="Helvetica"{pen}];')


def trace_dot(trace: dict) -> str:
    """Subgraph the tutor walked: matched concept violet, weak prerequisites red."""
    matched, weak = set(trace.get("matched", [])), set(trace.get("weak_prerequisites", []))
    nodes = list(dict.fromkeys([*trace.get("matched", []),
                                *[n for a, _, b in trace.get("edges", []) for n in (a, b)]]))
    lines = ["digraph G {", '  rankdir=LR; bgcolor="transparent";',
             f'  edge [color="#8B84A8", fontcolor="{TEXT}", fontsize=9];']
    for cid in nodes:
        fill = VIOLET if cid in matched else RED if cid in weak else GREY
        lines.append(_node(cid, fill, bold=cid in matched))
    for a, rel, b in trace.get("edges", []):
        style = "" if rel == "PREREQUISITE_OF" else ' [style=dashed, dir=none, label="related"]'
        lines.append(f'  "{a}" -> "{b}"{style};')
    lines.append("}")
    return "\n".join(lines)


def knowledge_map_dot(session: dict) -> str:
    """All 40 concepts grouped by cluster, coloured by mastery band."""
    lines = ["digraph G {", '  rankdir=LR; bgcolor="transparent"; nodesep=0.15; ranksep=0.5;',
             '  edge [color="#5B5478", arrowsize=0.6];']
    clusters: dict[str, list[str]] = {}
    for cid, c in CONCEPTS.items():
        clusters.setdefault(c["cluster"], []).append(cid)
    for i, (cluster, ids) in enumerate(clusters.items()):
        lines.append(f'  subgraph cluster_{i} {{ label="{cluster}"; fontcolor="#A79FD0"; '
                     'color="#2E2850"; style=rounded;')
        for cid in ids:
            lines.append("  " + _node(cid, BAND_COLOURS[mastery.band(session, cid)]))
        lines.append("  }")
    for cid, c in CONCEPTS.items():
        for pre in c["prerequisites"]:
            lines.append(f'  "{pre}" -> "{cid}";')
    lines.append("}")
    return "\n".join(lines)


def legend() -> None:
    st.markdown(" ".join(f":{colour}-badge[{label}]" for label, colour in
                         [("strong > 0.75", "green"), ("developing 0.4–0.75", "orange"),
                          ("weak < 0.4", "red"), ("unseen", "gray")]))
