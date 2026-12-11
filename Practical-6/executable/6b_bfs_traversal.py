"""Practical 6(b): Breadth-First Search (BFS) Graph Traversal.

Aim:
    Implement an adjacency-list Graph supporting vertex/edge insertion,
    Breadth-First Search (BFS) from a chosen starting vertex, level-order
    shortest hop distances, and component-wise BFS across disconnected graphs.

Complexity (V = number of vertices, E = number of edges):
    bfs / bfs_all      : O(V + E) time
    add_edge / vertex  : O(1) amortized time
    space              : O(V + E) adjacency list, O(V) queue & visited set

Usage:
    python 6b_bfs_traversal.py           # self-check, then interactive menu
    python 6b_bfs_traversal.py --demo    # demo + self-check, no input needed
"""

import argparse
from collections import deque
from typing import Any, Deque, Dict, List, Optional, Set


class Graph:
    """Adjacency-list graph (undirected by default) with BFS traversal."""

    def __init__(self, directed: bool = False) -> None:
        self.adj: Dict[Any, List[Any]] = {}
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

    def add_edge(self, u: Any, v: Any) -> None:
        # Ensure both endpoint vertices exist in the adjacency map
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].append(v)
        # Mirror edge for undirected graphs, avoiding duplicate self-loop entries
        if not self.directed and u != v:
            self.adj[v].append(u)

    # ---------------- traversals ----------------
    def _bfs_from(self, start: Any, visited: Set[Any]) -> List[Any]:
        order: List[Any] = []
        # FIFO queue drives level-by-level expansion; mark visited on enqueue
        queue: Deque[Any] = deque([start])
        visited.add(start)

        while queue:
            vertex = queue.popleft()
            order.append(vertex)
            # Mark neighbours visited when enqueued to avoid duplicate queue entries
            for neighbour in self.adj[vertex]:
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)
        return order

    def bfs(self, start: Any) -> List[Any]:
        """Returns BFS traversal order reachable from start; raises KeyError if missing."""
        if start not in self.adj:
            raise KeyError(f"Starting vertex {start!r} not found in graph")
        return self._bfs_from(start, set())

    def bfs_all(self, start: Optional[Any] = None) -> List[List[Any]]:
        """Returns BFS traversal per connected component (handles disconnected graphs)."""
        if not self.adj:
            return []
        if start is not None and start not in self.adj:
            raise KeyError(f"Starting vertex {start!r} not found in graph")

        visited: Set[Any] = set()
        components: List[List[Any]] = []
        # Visit chosen start vertex first (if given), then remaining vertices
        seeds = [start] + [v for v in self.adj if v != start] if start is not None else list(self.adj)
        for v in seeds:
            # Each unvisited seed initiates BFS for a new connected component
            if v not in visited:
                components.append(self._bfs_from(v, visited))
        return components

    def hop_distances(self, start: Any) -> Dict[Any, int]:
        """Unweighted shortest-path distances from start (-1 for unreachable vertices)."""
        if start not in self.adj:
            raise KeyError(f"Starting vertex {start!r} not found in graph")
        # -1 doubles as "unvisited" and "unreachable" sentinel
        dist: Dict[Any, int] = {v: -1 for v in self.adj}
        dist[start] = 0
        queue: Deque[Any] = deque([start])
        while queue:
            u = queue.popleft()
            # First time a vertex is reached in BFS gives its minimum hop count
            for nb in self.adj[u]:
                if dist[nb] == -1:
                    dist[nb] = dist[u] + 1
                    queue.append(nb)
        return dist

    # ---------------- display ----------------
    def render(self) -> List[str]:
        return [f"{v} -> {neighbors}" for v, neighbors in self.adj.items()]

    def display(self) -> None:
        if not self.adj:
            print("Graph is empty")
            return
        for line in self.render():
            print("  " + line)


def sample_graph() -> Graph:
    """Returns the canonical sample graph (with vertices 0..6)."""
    g = Graph()
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]:
        g.add_edge(u, v)
    return g


def demo() -> None:
    """Deterministic walkthrough of BFS on connected and disconnected graphs."""
    print("=" * 55)
    print("  PRACTICAL 6(b): BFS GRAPH TRAVERSAL")
    print("=" * 55)

    g = sample_graph()
    print("Adjacency List (sample graph):")
    g.display()
    print("BFS from 0     :", g.bfs(0))
    print("Hop distances  :", g.hop_distances(0))

    # Disconnected graph example
    g.add_edge(10, 11)
    g.add_vertex(12)
    print("\nAfter adding disconnected component (10-11) and isolated (12):")
    print("BFS reachable from 0 :", g.bfs(0))
    print("BFS all components   :", g.bfs_all(0))


def self_check() -> None:
    """Assert-based tests for empty, connected, disconnected, cyclic, and error cases."""
    empty = Graph()
    assert empty.is_empty() and len(empty) == 0
    assert empty.bfs_all() == []
    try:
        empty.bfs(0)
        raise AssertionError("bfs on empty graph must raise KeyError")
    except KeyError:
        pass

    g = sample_graph()
    assert g.bfs(0) == [0, 1, 2, 3, 4, 5, 6]
    assert g.bfs(3) == [3, 1, 0, 4, 2, 5, 6]
    assert g.hop_distances(0) == {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 2}
    assert g.bfs_all(0) == [[0, 1, 2, 3, 4, 5, 6]]

    try:
        g.bfs(999)
        raise AssertionError("bfs with missing vertex must raise KeyError")
    except KeyError:
        pass
    try:
        g.bfs_all(999)
        raise AssertionError("bfs_all with missing vertex must raise KeyError")
    except KeyError:
        pass

    # Cyclic graph + self-loop: every vertex visited once
    cyclic = Graph()
    for u, v in [(1, 2), (2, 3), (3, 1), (1, 1)]:
        cyclic.add_edge(u, v)
    order = cyclic.bfs(1)
    assert len(order) == 3 and set(order) == {1, 2, 3}

    # Disconnected graph with isolated vertex
    disc = sample_graph()
    disc.add_edge(10, 11)
    disc.add_vertex(12)
    assert disc.bfs(0) == [0, 1, 2, 3, 4, 5, 6]
    assert disc.bfs(10) == [10, 11]
    assert disc.bfs(12) == [12]
    comps = disc.bfs_all(0)
    assert comps == [[0, 1, 2, 3, 4, 5, 6], [10, 11], [12]]
    hops = disc.hop_distances(0)
    assert hops[10] == -1 and hops[11] == -1 and hops[12] == -1

    # Directed graph support
    dg = Graph(directed=True)
    for u, v in [(0, 1), (1, 2), (0, 2)]:
        dg.add_edge(u, v)
    assert dg.bfs(0) == [0, 1, 2]
    assert dg.hop_distances(0) == {0: 0, 1: 1, 2: 1}
    assert dg.bfs(2) == [2]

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


def _ask_edge(prompt: str) -> Optional[tuple]:
    tokens = _ask(prompt).replace(",", " ").split()
    if len(tokens) != 2:
        print("  Please enter two integers separated by space, e.g. 0 1")
        return None
    try:
        return int(tokens[0]), int(tokens[1])
    except ValueError:
        print("  Invalid input. Vertices must be integers.")
        return None


def menu() -> None:
    """Interactive BFS Graph menu; invalid input never raises."""
    options = [
        "Add Edge",
        "Load Sample Graph",
        "Run BFS",
        "Display Adjacency List",
        "Quick Demo",
        "Exit",
    ]
    g = Graph()
    try:
        while True:
            print("\n------ BFS GRAPH MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                edge = _ask_edge("Enter edge (u v): ")
                if edge is not None:
                    u, v = edge
                    g.add_edge(u, v)
                    print(f"  Added undirected edge ({u}, {v}).")
            elif choice == "2":
                g = sample_graph()
                print("  Loaded sample graph (vertices 0..6).")
            elif choice == "3":
                if g.is_empty():
                    print("  Graph is empty. Add edges or load the sample graph first.")
                    continue
                start = _ask_int("Starting vertex: ")
                if start is None:
                    continue
                try:
                    print(f"  BFS from {start}      :", g.bfs(start))
                    comps = g.bfs_all(start)
                    if len(comps) > 1:
                        print("  All components :", comps)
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
    parser = argparse.ArgumentParser(description="Practical 6(b): BFS Graph Traversal")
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
