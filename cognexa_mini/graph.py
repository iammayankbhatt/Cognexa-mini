"""Neo4j access: seed the knowledge graph and run the traversal queries the tutor needs.

Graph model
  (:Concept {id, name, cluster, difficulty, order_index, description})
  (:Chunk {concept_id, kind, text})        kind = note section, e.g. "Builds On"
  (:Concept)-[:HAS_CHUNK]->(:Chunk)
  (a:Concept)-[:PREREQUISITE_OF]->(b:Concept)   a must be learned before b
  (a:Concept)-[:RELATED_TO]->(b:Concept)        stored once, queried in both directions
All queries are parameterised.
"""

from __future__ import annotations

import os
from functools import cache

from dotenv import load_dotenv
from neo4j import Driver, GraphDatabase

MAX_DEPTH = 6  # upper bound for variable-length patterns; real depth is a parameter


def neo4j_uri() -> str:
    load_dotenv()  # process environment wins over .env (override=False)
    return os.getenv("NEO4J_URI", "bolt://localhost:7689")


@cache
def get_driver() -> Driver:
    uri = neo4j_uri()  # loads .env first
    auth = (os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "cognexa-password"))
    driver = GraphDatabase.driver(uri, auth=auth)
    driver.verify_connectivity()
    return driver


def run(query: str, **params) -> list[dict]:
    records, _, _ = get_driver().execute_query(query, params)
    return [r.data() for r in records]


# ------------------------------------------------------------------ seeding
def foreign_labels() -> list[str]:
    """Labels in the database that this app did not create (safety check before seeding)."""
    rows = run("CALL db.labels() YIELD label RETURN label")
    return [r["label"] for r in rows if r["label"] not in ("Concept", "Chunk")]


def seed(concepts: dict[str, dict], chunks: list[dict]) -> None:
    """Idempotently create concepts, chunks and edges with MERGE."""
    run("CREATE CONSTRAINT concept_id IF NOT EXISTS FOR (c:Concept) REQUIRE c.id IS UNIQUE")
    run("CREATE INDEX chunk_key IF NOT EXISTS FOR (k:Chunk) ON (k.concept_id, k.kind)")
    rows = [
        {key: c[key] for key in ("id", "name", "cluster", "difficulty", "order_index",
                                 "description")}
        for c in concepts.values()
    ]
    run("UNWIND $rows AS row MERGE (c:Concept {id: row.id}) SET c += row", rows=rows)
    run(
        """UNWIND $chunks AS ch
           MATCH (c:Concept {id: ch.concept_id})
           MERGE (k:Chunk {concept_id: ch.concept_id, kind: ch.kind})
           SET k.text = ch.text
           MERGE (c)-[:HAS_CHUNK]->(k)""",
        chunks=list(chunks),
    )
    prereq_edges = [{"a": pre, "b": cid} for cid, c in concepts.items()
                    for pre in c["prerequisites"]]
    run(
        """UNWIND $edges AS e
           MATCH (a:Concept {id: e.a}), (b:Concept {id: e.b})
           MERGE (a)-[:PREREQUISITE_OF]->(b)""",
        edges=prereq_edges,
    )
    related_edges = [{"a": cid, "b": rel} for cid, c in concepts.items()
                     for rel in c["related"] if cid < rel]
    run(
        """UNWIND $edges AS e
           MATCH (a:Concept {id: e.a}), (b:Concept {id: e.b})
           MERGE (a)-[:RELATED_TO]->(b)""",
        edges=related_edges,
    )


# ------------------------------------------------------------------ queries
def get_prerequisites(concept_id: str, depth: int = 2) -> list[dict]:
    """Prerequisites up to `depth` hops back: [{id, name, distance}], nearest first."""
    return run(
        f"""MATCH p = (pre:Concept)-[:PREREQUISITE_OF*1..{MAX_DEPTH}]->(c:Concept {{id: $id}})
           WHERE length(p) <= $depth
           RETURN pre.id AS id, pre.name AS name, pre.order_index AS order_index,
                  min(length(p)) AS distance
           ORDER BY distance, order_index""",
        id=concept_id,
        depth=depth,
    )


def get_prerequisite_edges(concept_id: str, depth: int = 2) -> list[tuple[str, str]]:
    """The PREREQUISITE_OF edges walked by get_prerequisites, as (from_id, to_id)."""
    rows = run(
        f"""MATCH p = (:Concept)-[:PREREQUISITE_OF*1..{MAX_DEPTH}]->(:Concept {{id: $id}})
           WHERE length(p) <= $depth
           UNWIND relationships(p) AS r
           RETURN DISTINCT startNode(r).id AS a, endNode(r).id AS b""",
        id=concept_id,
        depth=depth,
    )
    return [(r["a"], r["b"]) for r in rows]


def get_related(concept_id: str) -> list[str]:
    rows = run(
        """MATCH (:Concept {id: $id})-[:RELATED_TO]-(r:Concept)
           RETURN r.id AS id ORDER BY r.order_index""",
        id=concept_id,
    )
    return [r["id"] for r in rows]


def get_chunks(concept_ids: list[str], kinds: list[str]) -> list[dict]:
    """Chunks for the given concepts and section kinds, in the order the ids were given."""
    rows = run(
        """MATCH (c:Concept)-[:HAS_CHUNK]->(k:Chunk)
           WHERE c.id IN $ids AND k.kind IN $kinds
           RETURN k.concept_id AS concept_id, k.kind AS kind, k.text AS text""",
        ids=list(concept_ids),
        kinds=list(kinds),
    )
    rows.sort(key=lambda r: (concept_ids.index(r["concept_id"]), kinds.index(r["kind"])))
    return rows


def topological_order() -> list[str]:
    """Kahn's algorithm over PREREQUISITE_OF edges; ties broken by order_index."""
    nodes = run("MATCH (c:Concept) RETURN c.id AS id ORDER BY c.order_index")
    edges = run("MATCH (a:Concept)-[:PREREQUISITE_OF]->(b:Concept) RETURN a.id AS a, b.id AS b")
    order = [n["id"] for n in nodes]
    indegree = {cid: 0 for cid in order}
    for e in edges:
        indegree[e["b"]] += 1
    result: list[str] = []
    ready = [cid for cid in order if indegree[cid] == 0]
    while ready:
        current = ready.pop(0)
        result.append(current)
        for e in edges:
            if e["a"] == current:
                indegree[e["b"]] -= 1
                if indegree[e["b"]] == 0:
                    ready.append(e["b"])
        ready.sort(key=order.index)
    return result


def count_nodes() -> dict[str, int]:
    rows = run("MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n")
    return {r["label"]: r["n"] for r in rows}
