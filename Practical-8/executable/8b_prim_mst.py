"""Practical 8(b): Prim's Minimum Spanning Tree (MST).

Aim:
    Implement Prim's greedy Minimum Spanning Tree algorithm using a binary
    min-heap (heapq) over an adjacency-list weighted graph, handling empty,
    single-vertex, missing-start, and disconnected graphs cleanly.

Complexity (V = vertices, E = edges):
    prim  : O((V + E) log V) time using binary min-heap
    space : O(V + E) adjacency list, O(V + E) heap & visited set

Usage:
    python 8b_prim_mst.py           # self-check, then interactive menu
    python 8b_prim_mst.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import random
from typing import Any, Dict, List, Optional, Tuple


def prim(
    graph: Dict[Any, List[Tuple[Any, float]]],
    start: Optional[Any] = None,
) -> Tuple[List[Tuple[Any, Any, float]], float]:
    """Computes MST edges and total weight; raises ValueError if disconnected."""
    if not graph:
        return [], 0

    # Pick the first vertex as root if none is specified; validate explicit start
    if start is None:
        start = next(iter(graph))
    elif start not in graph:
        raise KeyError(f"Start vertex {start!r} not found in graph")

    # Min-heap holds (weight, tie_breaker, vertex, parent); tie_breaker avoids comparing vertices
    visited = set()
    tie = 0
    min_heap: List[Tuple[float, int, Any, Optional[Any]]] = [(0, tie, start, None)]
    mst: List[Tuple[Any, Any, float]] = []
    total_cost: float = 0

    while min_heap:
        weight, _, vertex, parent = heapq.heappop(min_heap)
        # Lazy deletion: ignore stale heap entries for already-visited vertices
        if vertex in visited:
            continue

        # Add vertex to the MST cut and record the tree edge from its parent
        visited.add(vertex)
        total_cost += weight
        if parent is not None:
            mst.append((parent, vertex, weight))

        # Push edges crossing the cut into unvisited neighbors
        for neighbor, edge_weight in graph[vertex]:
            if neighbor not in visited:
                tie += 1
                heapq.heappush(min_heap, (edge_weight, tie, neighbor, vertex))

    # Unreachable vertices mean the graph is disconnected
    if len(visited) != len(graph):
        raise ValueError("Graph is disconnected; MST does not exist")

    return mst, total_cost


def sample_graph() -> Dict[int, List[Tuple[int, int]]]:
    return {
        0: [(1, 10), (2, 6), (3, 5)],
        1: [(0, 10), (3, 15)],
        2: [(0, 6), (3, 4)],
        3: [(0, 5), (1, 15), (2, 4)],
    }


def _kruskal_reference_cost(graph: Dict[Any, List[Tuple[Any, float]]]) -> float:
    """Reference Kruskal cost used by self_check to cross-verify Prim."""
    parent = {v: v for v in graph}

    def find(x: Any) -> Any:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    # Flatten adjacency lists and sort ascending for Kruskal cross-verification
    edges: List[Tuple[float, Any, Any]] = []
    for u, nbrs in graph.items():
        for v, w in nbrs:
            edges.append((w, u, v))
    edges.sort(key=lambda e: e[0])

    cost: float = 0
    picked = 0
    for w, u, v in edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[rv] = ru
            cost += w
            picked += 1
    if len(graph) > 0 and picked != len(graph) - 1:
        raise ValueError("Graph is disconnected")
    return cost


def demo() -> None:
    """Deterministic walkthrough of Prim's MST algorithm."""
    print("=" * 55)
    print("  PRACTICAL 8(b): PRIM'S MST ALGORITHM")
    print("=" * 55)

    graph = sample_graph()
    print("Adjacency List:")
    for v, nbrs in graph.items():
        print(f"  {v} -> {nbrs}")
    mst, cost = prim(graph, start=0)
    print("Prim MST  :", mst)
    print("Total Cost:", cost)


def self_check() -> None:
    """Assert-based tests for empty, single-vertex, disconnected, and random graphs."""
    # Empty and single-vertex graphs
    assert prim({}) == ([], 0)
    assert prim({0: []}) == ([], 0)
    assert prim({-1: [(-1, 5)]}, start=-1) == ([], 0)

    # Canonical graph (and starting from different roots yields same total weight)
    graph = sample_graph()
    mst, cost = prim(graph, start=0)
    assert mst == [(0, 3, 5), (3, 2, 4), (0, 1, 10)]
    assert len(mst) == len(graph) - 1 and cost == 19
    for s in graph:
        m, c = prim(graph, start=s)
        assert len(m) == len(graph) - 1 and c == 19

    # Missing start vertex
    try:
        prim(graph, start=99)
        raise AssertionError("Missing start vertex must raise KeyError")
    except KeyError:
        pass

    # Disconnected graphs must raise ValueError
    for disc in [
        {0: [], 1: []},
        {0: [(1, 2)], 1: [(0, 2)], 2: []},
        {0: [(1, 3)], 1: [(0, 3)], 2: [(3, 4)], 3: [(2, 4)]},
    ]:
        try:
            prim(disc, start=0)
            raise AssertionError("Disconnected graph must raise ValueError")
        except ValueError:
            pass

    # Randomized connected graphs cross-checked against Kruskal
    rng = random.Random(42)
    for _ in range(100):
        n = rng.randint(2, 12)
        g: Dict[int, List[Tuple[int, float]]] = {v: [] for v in range(n)}
        for u in range(n - 1):
            w = rng.randint(1, 50)
            g[u].append((u + 1, w))
            g[u + 1].append((u, w))
        for _ in range(rng.randint(0, n * 2)):
            u, v, w = rng.randint(0, n - 1), rng.randint(0, n - 1), rng.randint(-10, 50)
            g[u].append((v, w))
            g[v].append((u, w))
        p_mst, p_cost = prim(g, start=rng.randint(0, n - 1))
        assert len(p_mst) == n - 1
        assert p_cost == _kruskal_reference_cost(g)

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def _ask_weighted_edge(prompt: str) -> Optional[Tuple[int, int, float]]:
    tokens = _ask(prompt).replace(",", " ").split()
    if len(tokens) != 3:
        print("  Please enter three values (u v weight), e.g. 0 1 10")
        return None
    try:
        u, v = int(tokens[0]), int(tokens[1])
        w_str = tokens[2]
        w: float = int(w_str) if w_str.lstrip("+-").isdigit() else float(w_str)
        return u, v, w
    except ValueError:
        print("  Invalid input. Vertices must be integers and weight a number.")
        return None


def menu() -> None:
    """Interactive Prim MST menu; invalid input never raises."""
    options = [
        "Add Weighted Edge",
        "Load Sample Graph",
        "Compute Prim MST",
        "Display Graph",
        "Quick Demo",
        "Exit",
    ]
    graph: Dict[int, List[Tuple[int, float]]] = {}
    try:
        while True:
            print("\n------ PRIM MST MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                edge = _ask_weighted_edge("Enter edge (u v weight): ")
                if edge is not None:
                    u, v, w = edge
                    graph.setdefault(u, []).append((v, w))
                    if u != v:
                        graph.setdefault(v, []).append((u, w))
                    print(f"  Added undirected edge ({u}, {v}, w={w}).")
            elif choice == "2":
                graph = {k: list(v) for k, v in sample_graph().items()}
                print("  Loaded sample graph (4 vertices, 5 undirected edges).")
            elif choice == "3":
                if not graph:
                    print("  Graph is empty. Add edges or load the sample graph first.")
                    continue
                raw = _ask(f"Start vertex (default {next(iter(graph))}): ")
                if raw == "":
                    start: Any = next(iter(graph))
                else:
                    try:
                        start = int(raw)
                    except ValueError:
                        print("  Invalid vertex. Must be an integer.")
                        continue
                try:
                    mst, cost = prim(graph, start=start)
                    print("  Prim MST  :", mst)
                    print("  Total Cost:", cost)
                except (KeyError, ValueError) as exc:
                    print(f"  Cannot compute MST: {exc}")
            elif choice == "4":
                if not graph:
                    print("  Graph is empty.")
                else:
                    for v, nbrs in graph.items():
                        print(f"  {v} -> {nbrs}")
            elif choice == "5":
                demo()
            elif choice == "6":
                print("Exiting.")
                return
            else:
                print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Practical 8(b): Prim's MST")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="run demo() and self_check() without any input",
    )
    args = parser.parse_args()
    if args.demo:
        demo()
        self_check()
    else:
        self_check()
        menu()


if __name__ == "__main__":
    main()
