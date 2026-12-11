"""Practical 8(a): Kruskal's Minimum Spanning Tree (MST).

Aim:
    Implement Kruskal's greedy Minimum Spanning Tree algorithm using a
    Disjoint-Set (Union-Find) structure with path compression and union by rank,
    supporting connected graphs, single-vertex graphs, and clean rejection of
    disconnected graphs.

Complexity (V = vertices, E = edges):
    sort edges       : O(E log E) = O(E log V) time
    union-find steps : O(E * alpha(V)) ~= O(E) time
    total time       : O(E log E)
    space            : O(V + E)

Usage:
    python 8a_kruskal_mst.py           # self-check, then interactive menu
    python 8a_kruskal_mst.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import random
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union


class DisjointSet:
    """Union-Find with path compression and union by rank."""

    def __init__(self, items: Iterable[Any]) -> None:
        # Initialize each vertex as its own singleton root with rank 0
        self.parent: Dict[Any, Any] = {x: x for x in items}
        self.rank: Dict[Any, int] = {x: 0 for x in self.parent}

    def find(self, x: Any) -> Any:
        # Path compression: point visited nodes directly to the root
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: Any, y: Any) -> bool:
        rx = self.find(x)
        ry = self.find(y)
        # Same root means adding (x, y) would create a cycle
        if rx == ry:
            return False
        # Union by rank: attach shallower tree under deeper root
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1
        return True


def kruskal(
    vertices: Union[int, Iterable[Any]],
    edges: Sequence[Tuple[Any, Any, float]],
) -> Tuple[List[Tuple[Any, Any, float]], float]:
    """Computes MST edges and total weight; raises ValueError if disconnected."""
    # Support either vertex count n (0..n-1) or an explicit iterable of vertex labels
    if isinstance(vertices, int):
        if vertices < 0:
            raise ValueError("Number of vertices cannot be negative")
        vertex_list: List[Any] = list(range(vertices))
        valid_set = set(vertex_list)
    else:
        vertex_list = list(dict.fromkeys(vertices))
        valid_set = set(vertex_list)

    n = len(vertex_list)
    if n == 0:
        return [], 0

    # Reject edges with endpoints outside the declared vertex set
    for u, v, _ in edges:
        if u not in valid_set or v not in valid_set:
            raise ValueError(f"Edge ({u}, {v}) references unknown vertex")

    # Sort edges in non-decreasing weight order for Kruskal's greedy pass
    dsu = DisjointSet(vertex_list)
    sorted_edges = sorted(edges, key=lambda e: e[2])

    mst: List[Tuple[Any, Any, float]] = []
    total_cost: float = 0
    # Add lightest edges that merge distinct components; stop early at n - 1 edges
    for u, v, weight in sorted_edges:
        if dsu.union(u, v):
            mst.append((u, v, weight))
            total_cost += weight
            if len(mst) == n - 1:
                break

    # Fewer than n - 1 edges implies the graph has multiple connected components
    if len(mst) != n - 1:
        raise ValueError("Graph is disconnected; MST does not exist")

    return mst, total_cost


def sample_data() -> Tuple[int, List[Tuple[int, int, int]]]:
    return 4, [
        (0, 1, 10),
        (0, 2, 6),
        (0, 3, 5),
        (1, 3, 15),
        (2, 3, 4),
    ]


def _prim_reference_cost(vertices: int, edges: Sequence[Tuple[int, int, float]]) -> float:
    """Reference Prim cost used by self_check to cross-verify Kruskal."""
    if vertices <= 1:
        return 0
    adj: Dict[int, List[Tuple[int, float]]] = {v: [] for v in range(vertices)}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    visited = set()
    heap: List[Tuple[float, int]] = [(0, 0)]
    cost: float = 0
    # Greedily expand the MST cut using the cheapest frontier edge
    while heap:
        w, u = heapq.heappop(heap)
        # Skip stale heap entries for vertices already in the MST
        if u in visited:
            continue
        visited.add(u)
        cost += w
        for nb, ew in adj[u]:
            if nb not in visited:
                heapq.heappush(heap, (ew, nb))
    if len(visited) != vertices:
        raise ValueError("Graph is disconnected")
    return cost


def demo() -> None:
    """Deterministic walkthrough of Kruskal's MST algorithm."""
    print("=" * 55)
    print("  PRACTICAL 8(a): KRUSKAL'S MST ALGORITHM")
    print("=" * 55)

    vertices, edges = sample_data()
    print(f"Vertices: {vertices}")
    print(f"Edges   : {edges}")
    mst, cost = kruskal(vertices, edges)
    print("Kruskal MST:", mst)
    print("Total Cost :", cost)


def self_check() -> None:
    """Assert-based tests for empty, single-vertex, disconnected, cyclic, and random graphs."""
    # Empty and single-vertex graphs
    assert kruskal(0, []) == ([], 0)
    assert kruskal(1, []) == ([], 0)
    assert kruskal(1, [(0, 0, 7)]) == ([], 0)

    # Canonical graph
    vertices, edges = sample_data()
    snapshot = list(edges)
    mst, cost = kruskal(vertices, edges)
    assert edges == snapshot, "kruskal() must not mutate caller's edge list"
    assert mst == [(2, 3, 4), (0, 3, 5), (0, 1, 10)]
    assert len(mst) == vertices - 1 and cost == 19

    # Disconnected graphs must raise ValueError
    for disc_v, disc_e in [
        (2, []),
        (4, [(0, 1, 3), (2, 3, 4)]),
        (4, [(0, 1, 2), (1, 2, 3)]),  # isolated vertex 3
    ]:
        try:
            kruskal(disc_v, disc_e)
            raise AssertionError("Disconnected graph must raise ValueError")
        except ValueError:
            pass

    # Randomized connected & disconnected graphs cross-checked against Prim
    rng = random.Random(42)
    for _ in range(100):
        n = rng.randint(2, 12)
        rand_edges: List[Tuple[int, int, int]] = []
        # Spanning chain guarantees connectivity before adding random extra edges
        for u in range(n - 1):
            rand_edges.append((u, u + 1, rng.randint(1, 50)))
        for _ in range(rng.randint(0, n * 2)):
            u, v = rng.randint(0, n - 1), rng.randint(0, n - 1)
            rand_edges.append((u, v, rng.randint(-10, 50)))
        k_mst, k_cost = kruskal(n, rand_edges)
        assert len(k_mst) == n - 1
        assert k_cost == _prim_reference_cost(n, rand_edges)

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
    """Interactive Kruskal MST menu; invalid input never raises."""
    options = [
        "Add Weighted Edge",
        "Load Sample Graph",
        "Compute Kruskal MST",
        "Display Edges",
        "Quick Demo",
        "Exit",
    ]
    edge_list: List[Tuple[int, int, float]] = []
    vertex_set: List[int] = []
    try:
        while True:
            print("\n------ KRUSKAL MST MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                edge = _ask_weighted_edge("Enter edge (u v weight): ")
                if edge is not None:
                    u, v, w = edge
                    edge_list.append((u, v, w))
                    for node in (u, v):
                        if node not in vertex_set:
                            vertex_set.append(node)
                    print(f"  Added edge ({u}, {v}, w={w}).")
            elif choice == "2":
                n, sample_edges = sample_data()
                vertex_set = list(range(n))
                edge_list = list(sample_edges)
                print("  Loaded sample graph (4 vertices, 5 edges).")
            elif choice == "3":
                if not vertex_set:
                    print("  Graph is empty. Add edges or load the sample graph first.")
                    continue
                try:
                    mst, cost = kruskal(vertex_set, edge_list)
                    print("  Kruskal MST:", mst)
                    print("  Total Cost :", cost)
                except ValueError as exc:
                    print(f"  Cannot compute MST: {exc}")
            elif choice == "4":
                if not edge_list:
                    print("  No edges in graph.")
                else:
                    print(f"  Vertices: {sorted(vertex_set)}")
                    print(f"  Edges   : {edge_list}")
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
    parser = argparse.ArgumentParser(description="Practical 8(a): Kruskal's MST")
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
