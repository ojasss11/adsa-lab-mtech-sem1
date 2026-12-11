"""Practical 6(c): Dijkstra's Single-Source Shortest Path Algorithm.

Aim:
    Implement a WeightedGraph supporting non-negative edge weights and
    Dijkstra's algorithm using a binary min-heap (heapq) to compute shortest
    distances and reconstruct shortest paths from a given source vertex,
    handling missing source vertices and unreachable components safely.

Complexity (V = number of vertices, E = number of edges):
    dijkstra         : O((V + E) log V) time using binary heap
    reconstruct_path : O(V) time
    space            : O(V + E) adjacency list, O(V) distance/parent/heap

Usage:
    python 6c_dijkstra_shortest_path.py           # self-check, then interactive menu
    python 6c_dijkstra_shortest_path.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import math
from typing import Any, Dict, List, Optional, Tuple


class WeightedGraph:
    """Weighted graph (undirected by default) enforcing non-negative weights."""

    def __init__(self, directed: bool = False) -> None:
        self.adj: Dict[Any, List[Tuple[Any, float]]] = {}
        self.directed: bool = directed

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return len(self.adj)

    def is_empty(self) -> bool:
        return not self.adj

    def vertices(self) -> List[Any]:
        return list(self.adj.keys())

    # ---------------- updates ----------------
    def add_vertex(self, v: Any) -> None:
        if v not in self.adj:
            self.adj[v] = []

    def add_edge(self, u: Any, v: Any, weight: float) -> None:
        # Dijkstra's greedy invariant fails with negative weights
        if weight < 0:
            raise ValueError(f"Negative edge weight {weight} is not allowed in Dijkstra")
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].append((v, weight))
        # Mirror edge for undirected graphs, avoiding duplicate self-loop entries
        if not self.directed and u != v:
            self.adj[v].append((u, weight))

    # ---------------- shortest paths ----------------
    def dijkstra(self, source: Any) -> Tuple[Dict[Any, float], Dict[Any, Optional[Any]]]:
        """Computes shortest distances and parent pointers from source.

        Raises:
            KeyError: if source is not in the graph.
            ValueError: if any reachable edge has a negative weight.
        """
        if source not in self.adj:
            raise KeyError(f"Source vertex {source!r} not found in graph")

        # Initialize tentative distances to infinity and parent pointers for path recovery
        distance: Dict[Any, float] = {v: math.inf for v in self.adj}
        parent: Dict[Any, Optional[Any]] = {v: None for v in self.adj}
        distance[source] = 0

        # Monotonic tie-breaker prevents heapq from comparing vertex objects directly
        tie = 0
        pq: List[Tuple[float, int, Any]] = [(0, tie, source)]
        while pq:
            cur_dist, _, u = heapq.heappop(pq)
            # Skip stale heap entries superseded by a shorter path already settled
            if cur_dist > distance[u]:
                continue
            for neighbour, weight in self.adj[u]:
                if weight < 0:
                    raise ValueError(f"Negative weight {weight} on edge ({u}, {neighbour})")
                # Edge relaxation: check if routing through u improves distance[neighbour]
                new_dist = cur_dist + weight
                if new_dist < distance[neighbour]:
                    distance[neighbour] = new_dist
                    parent[neighbour] = u
                    tie += 1
                    heapq.heappush(pq, (new_dist, tie, neighbour))

        return distance, parent

    @staticmethod
    def reconstruct_path(
        parent: Dict[Any, Optional[Any]],
        source: Any,
        target: Any,
    ) -> Optional[List[Any]]:
        """Reconstructs source -> target path from parent map; None if unreachable."""
        # Reject unknown targets or non-source nodes that were never reached
        if target not in parent:
            return None
        if target != source and parent[target] is None:
            return None

        # Follow parent pointers backward from target to source
        path: List[Any] = []
        cur: Optional[Any] = target
        while cur is not None:
            path.append(cur)
            if cur == source:
                break
            cur = parent[cur]

        # Verify chain actually terminated at source, then reverse to source -> target
        if path[-1] != source:
            return None
        path.reverse()
        return path

    # ---------------- display ----------------
    def render(self) -> List[str]:
        return [f"{v} -> {neighbors}" for v, neighbors in self.adj.items()]

    def display(self) -> None:
        if not self.adj:
            print("Graph is empty")
            return
        for line in self.render():
            print("  " + line)


def sample_graph() -> WeightedGraph:
    """Returns the canonical weighted sample graph (vertices 0..4)."""
    g = WeightedGraph()
    edges = [
        (0, 1, 4),
        (0, 2, 2),
        (1, 2, 1),
        (1, 3, 5),
        (2, 3, 8),
        (2, 4, 10),
        (3, 4, 2),
    ]
    for u, v, w in edges:
        g.add_edge(u, v, w)
    return g


def demo() -> None:
    """Deterministic walkthrough of Dijkstra shortest distances and paths."""
    print("=" * 55)
    print("  PRACTICAL 6(c): DIJKSTRA'S SHORTEST PATH")
    print("=" * 55)

    g = sample_graph()
    print("Weighted Adjacency List (sample graph):")
    g.display()

    source = 0
    distances, parents = g.dijkstra(source)
    print(f"\nShortest paths from vertex {source}:")
    for v in sorted(distances):
        path = g.reconstruct_path(parents, source, v)
        print(f"  Vertex {v}: dist={distances[v]}  path={path}")

    # Unreachable vertex showcase
    g.add_edge(10, 11, 7)
    distances, parents = g.dijkstra(source)
    print("\nWith disconnected component (10-11):")
    print(f"  Vertex 10: dist={distances[10]}  path={g.reconstruct_path(parents, source, 10)}")


def self_check() -> None:
    """Assert-based tests for distances, paths, unreachable nodes, and validation."""
    # Empty graph
    empty = WeightedGraph()
    assert empty.is_empty() and len(empty) == 0
    try:
        empty.dijkstra(0)
        raise AssertionError("dijkstra on empty graph must raise KeyError")
    except KeyError:
        pass

    # Negative weight rejection
    neg = WeightedGraph()
    try:
        neg.add_edge(0, 1, -3)
        raise AssertionError("negative weight must raise ValueError")
    except ValueError:
        pass

    # Canonical graph
    g = sample_graph()
    dist, parent = g.dijkstra(0)
    assert dist == {0: 0, 1: 3, 2: 2, 3: 8, 4: 10}
    assert g.reconstruct_path(parent, 0, 0) == [0]
    assert g.reconstruct_path(parent, 0, 1) == [0, 2, 1]
    assert g.reconstruct_path(parent, 0, 2) == [0, 2]
    assert g.reconstruct_path(parent, 0, 3) == [0, 2, 1, 3]
    assert g.reconstruct_path(parent, 0, 4) == [0, 2, 1, 3, 4]

    # Missing source
    try:
        g.dijkstra(999)
        raise AssertionError("dijkstra with missing source must raise KeyError")
    except KeyError:
        pass

    # Disconnected / unreachable vertices
    g.add_edge(10, 11, 5)
    g.add_vertex(12)
    dist, parent = g.dijkstra(0)
    assert math.isinf(dist[10]) and math.isinf(dist[11]) and math.isinf(dist[12])
    assert g.reconstruct_path(parent, 0, 10) is None
    assert g.reconstruct_path(parent, 0, 12) is None
    assert g.reconstruct_path(parent, 0, 999) is None

    # Directed weighted graph
    dg = WeightedGraph(directed=True)
    dg.add_edge(0, 1, 2)
    dg.add_edge(1, 2, 3)
    dg.add_edge(2, 0, 1)
    d_dist, d_parent = dg.dijkstra(1)
    assert d_dist == {0: 4, 1: 0, 2: 3}
    assert dg.reconstruct_path(d_parent, 1, 0) == [1, 2, 0]

    # Zero-weight edges allowed
    zg = WeightedGraph()
    zg.add_edge(0, 1, 0)
    zg.add_edge(1, 2, 0)
    z_dist, z_parent = zg.dijkstra(0)
    assert z_dist == {0: 0, 1: 0, 2: 0}
    assert zg.reconstruct_path(z_parent, 0, 2) == [0, 1, 2]

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str) -> str:
    # Convert EOF/Ctrl+C into _EndOfInput for clean menu exit
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def _ask_int(prompt: str) -> Optional[int]:
    raw = _ask(prompt)
    if not raw:
        print("  No value entered.")
        return None
    try:
        return int(raw)
    except ValueError:
        print("  Invalid input. Vertex must be an integer.")
        return None


def _ask_weighted_edge(prompt: str) -> Optional[Tuple[int, int, float]]:
    tokens = _ask(prompt).replace(",", " ").split()
    if len(tokens) != 3:
        print("  Please enter three values (u v weight), e.g. 0 1 4")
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
    """Interactive Dijkstra Graph menu; invalid input never raises."""
    options = [
        "Add Weighted Edge",
        "Load Sample Graph",
        "Run Dijkstra",
        "Display Adjacency List",
        "Quick Demo",
        "Exit",
    ]
    g = WeightedGraph()
    try:
        while True:
            print("\n------ DIJKSTRA SHORTEST PATH MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                edge = _ask_weighted_edge("Enter edge (u v weight): ")
                if edge is not None:
                    u, v, w = edge
                    try:
                        g.add_edge(u, v, w)
                        print(f"  Added undirected edge ({u}, {v}, w={w}).")
                    except ValueError as exc:
                        print(f"  {exc}")
            elif choice == "2":
                g = sample_graph()
                print("  Loaded weighted sample graph (vertices 0..4).")
            elif choice == "3":
                if g.is_empty():
                    print("  Graph is empty. Add edges or load the sample graph first.")
                    continue
                source = _ask_int("Source vertex: ")
                if source is None:
                    continue
                try:
                    distances, parents = g.dijkstra(source)
                    print(f"  Shortest paths from {source}:")
                    for v in sorted(distances):
                        if math.isinf(distances[v]):
                            print(f"    Vertex {v}: unreachable")
                        else:
                            path = g.reconstruct_path(parents, source, v)
                            print(f"    Vertex {v}: dist={distances[v]}  path={path}")
                except KeyError as exc:
                    print(f"  {exc}")
            elif choice == "4":
                g.display()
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
    # Parse --demo flag to support non-interactive execution
    parser = argparse.ArgumentParser(
        description="Practical 6(c): Dijkstra's Shortest Path"
    )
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
