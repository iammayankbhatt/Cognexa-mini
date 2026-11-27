"""How it works: a short explanation of the pipeline."""

import streamlit as st

st.title("How it works")
st.markdown("""
Cognexa Mini answers DSA questions from a **prerequisite knowledge graph** stored in Neo4j:
40 concepts, each with five note sections stored as chunks, linked by
`PREREQUISITE_OF` edges (A must be learned before B) and a few `RELATED_TO` edges.
""")

st.graphviz_chart("""
digraph G {
  rankdir=LR; bgcolor="transparent";
  node [shape=box, style="filled,rounded", fillcolor="#17142A", color="#7C3AED",
        fontcolor="#ECEAF5", fontname="Helvetica"];
  edge [color="#8B84A8"];
  q [label="Question"];
  c [label="1. Classify\\nLLM JSON, or offline\\nalias/keyword + embeddings"];
  t [label="2. Traverse (Cypher)\\nprerequisites depth <= 2\\nrelated depth 1"];
  g [label="3. Gather chunks\\nby intent, ~2500 tokens\\nweak prerequisites first"];
  a [label="4. Answer\\nonly from context\\ncite [[concept]]"];
  m [label="Session mastery\\n(quiz results)", fillcolor="#2A2545"];
  q -> c -> t -> g -> a;
  m -> t [style=dashed, label="weak = < 0.6"];
  q -> p [constraint=true];
  p [label="Plain RAG baseline\\ntop-6 cosine chunks\\nno graph", fillcolor="#2A2545"];
  p -> a [style=dashed];
}
""")

st.markdown("""
**1. Classify.** With a Groq key, the LLM returns JSON with the concepts the question is about and
an intent (explain, debug, example, complexity). If the JSON is invalid or confidence is below
0.5, or there is no key, an offline classifier scores aliases, keywords and names and adds
embedding similarity to each concept description. Off-topic questions are politely declined.

**2. Traverse.** Cypher walks `PREREQUISITE_OF` edges up to two hops back from each matched
concept, plus one hop of `RELATED_TO`. Concepts are ranked: matched first, then *weak*
prerequisites (session mastery below 0.6, or never practised), nearest first, then the rest.

**3. Gather.** Chunks are chosen by intent (a debugging question gets *How It Works*, *Common
Mistakes* and *Builds On*), within a ~2500-token budget, each labelled `[concept/section]`.

**4. Answer.** The LLM must use only that context, connect the answer to any weak prerequisite,
and cite concepts as `[[id]]`. Offline, the answer is assembled from the chunks under headings.

**Plain RAG** embeds the same 200 chunks with `all-MiniLM-L6-v2` and takes the six most similar.
It cannot follow an edge, so when a symptom (*RecursionError*) is really about an unnamed
prerequisite (*the call stack*), it only finds it if the wording happens to be similar.

**Quiz → mastery → recommendations.** Each answer updates mastery with
`m ← m + 0.3·w·(r − m)`; a wrong answer can flag a weak prerequisite. The recommender walks
prerequisite edges backwards from a weak concept to the deepest gap whose own prerequisites are
mastered. The baseline just suggests the next concept in fixed order.
""")
