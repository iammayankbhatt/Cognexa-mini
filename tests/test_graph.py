"""Graph traversal tests (need Neo4j running and seeded)."""

import pytest

from cognexa_mini import graph


def test_depth_one_returns_direct_prerequisites_only():
    ids = {p["id"] for p in graph.get_prerequisites("recursion", depth=1)}
    assert ids == {"call_stack"}


def test_depth_two_adds_grandparents_with_distance():
    rows = graph.get_prerequisites("recursion", depth=2)
    distance = {r["id"]: r["distance"] for r in rows}
    assert distance == {"call_stack": 1, "functions": 2, "stack_heap_memory": 2}


@pytest.mark.parametrize("depth", [1, 2, 3])
def test_traversal_never_exceeds_depth(depth):
    assert all(r["distance"] <= depth for r in graph.get_prerequisites("dijkstra", depth))


def test_related_is_undirected():
    assert graph.get_related("call_stack") == ["stack"]
    assert graph.get_related("stack") == ["call_stack"]


def test_topological_order_respects_every_edge():
    order = graph.topological_order()
    assert len(order) == 40
    pos = {cid: i for i, cid in enumerate(order)}
    edges = graph.run(
        "MATCH (a:Concept)-[:PREREQUISITE_OF]->(b:Concept) RETURN a.id AS a, b.id AS b"
    )
    assert all(pos[e["a"]] < pos[e["b"]] for e in edges)
