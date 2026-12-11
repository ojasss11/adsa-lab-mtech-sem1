"""Practical 6(a): Depth-First Search (DFS) Graph Traversal.

Aim:
    Implement an adjacency-list Graph supporting vertex/edge insertion and
    Depth-First Search (DFS) from a chosen starting vertex, as well as full
    component-wise DFS traversal across disconnected graphs.

Complexity (V = number of vertices, E = number of edges):
    dfs / dfs_all      : O(V + E) time
    add_edge / vertex  : O(1) amortized time
    space              : O(V + E) adjacency list, O(V) visited set & recursion stack

Usage:
    python 6a_dfs_traversal.py           # self-check, then interactive menu
    python 6a_dfs_traversal.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import Any, Dict, List, Optional, Set


class Graph:
    """Adjacency-list graph (undirected by default) with DFS traversal."""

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
    def _dfs_util(self, vertex: Any, visited: Set[Any], order: List[Any]) -> None:
        # Mark current vertex visited on entry to prevent cycles/re-visits
        visited.add(vertex)
        order.append(vertex)
        # Recursively dive into each unvisited neighbour before backtracking
        for neighbour in self.adj[vertex]:
            if neighbour not in visited:
                self._dfs_util(neighbour, visited, order)

    def dfs(self, start: Any) -> List[Any]:
        """Returns DFS traversal order reachable from start; raises KeyError if missing."""
        if start not in self.adj:
            raise KeyError(f"Starting vertex {start!r} not found in graph")
        visited: Set[Any] = set()
        order: List[Any] = []
        self._dfs_util(start, visited, order)
        return order

    def dfs_all(self, start: Optional[Any] = None) -> List[List[Any]]:
        """Returns DFS traversal per connected component (handles disconnected graphs)."""
        if not self.adj:
            return []
        if start is not None and start not in self.adj:
            raise KeyError(f"Starting vertex {start!r} not found in graph")

        visited: Set[Any] = set()
        components: List[List[Any]] = []
        # Visit chosen start vertex first (if given), then remaining vertices
        seeds = [start] + [v for v in self.adj if v != start] if start is not None else list(self.adj)
        for v in seeds:
            # Each unvisited seed starts a new connected component traversal
            if v not in visited:
                comp: List[Any] = []
                self._dfs_util(v, visited, comp)
                components.append(comp)
        return components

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
    """Deterministic walkthrough of DFS on connected and disconnected graphs."""
    print("=" * 55)
    print("  PRACTICAL 6(a): DFS GRAPH TRAVERSAL")
    print("=" * 55)

    g = sample_graph()
    print("Adjacency List (sample graph):")
    g.display()
    print("DFS from 0:", g.dfs(0))
    print("DFS from 3:", g.dfs(3))

    # Disconnected graph example
    g.add_edge(10, 11)
    g.add_vertex(12)
    print("\nAfter adding disconnected component (10-11) and isolated (12):")
    print("DFS reachable from 0 :", g.dfs(0))
    print("DFS all components   :", g.dfs_all(0))


def self_check() -> None:
    """Assert-based tests for empty, connected, disconnected, cyclic, and error cases."""
    # Empty graph
    empty = Graph()
    assert empty.is_empty() and len(empty) == 0
    assert empty.dfs_all() == []
    try:
        empty.dfs(0)
        raise AssertionError("dfs on empty graph must raise KeyError")
    except KeyError:
        pass

    # Canonical tree-like graph
    g = sample_graph()
    assert g.dfs(0) == [0, 1, 3, 4, 2, 5, 6]
    assert g.dfs(3) == [3, 1, 0, 2, 5, 6, 4]
    assert g.dfs_all(0) == [[0, 1, 3, 4, 2, 5, 6]]

    # Missing starting vertex
    try:
        g.dfs(999)
        raise AssertionError("dfs with missing vertex must raise KeyError")
    except KeyError:
        pass
    try:
        g.dfs_all(999)
        raise AssertionError("dfs_all with missing vertex must raise KeyError")
    except KeyError:
        pass

    # Cyclic graph + self-loop: every vertex visited once
    cyclic = Graph()
    for u, v in [(1, 2), (2, 3), (3, 1), (1, 1)]:
        cyclic.add_edge(u, v)
    order = cyclic.dfs(1)
    assert len(order) == 3 and set(order) == {1, 2, 3}

    # Disconnected graph with isolated vertex
    disc = sample_graph()
    disc.add_edge(10, 11)
    disc.add_vertex(12)
    assert disc.dfs(0) == [0, 1, 3, 4, 2, 5, 6]
    assert disc.dfs(10) == [10, 11]
    assert disc.dfs(12) == [12]
    comps = disc.dfs_all(0)
    assert comps == [[0, 1, 3, 4, 2, 5, 6], [10, 11], [12]]
    flat = [v for comp in comps for v in comp]
    assert len(flat) == len(disc) and set(flat) == set(disc.vertices())

    # Directed graph support
    dg = Graph(directed=True)
    for u, v in [(0, 1), (1, 2)]:
        dg.add_edge(u, v)
    assert dg.dfs(0) == [0, 1, 2]
    assert dg.dfs(2) == [2]
    assert dg.dfs_all(2) == [[2], [0, 1]]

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
    """Interactive DFS Graph menu; invalid input never raises."""
    options = [
        "Add Edge",
        "Load Sample Graph",
        "Run DFS",
        "Display Adjacency List",
        "Quick Demo",
        "Exit",
    ]
    g = Graph()
    try:
        while True:
            print("\n------ DFS GRAPH MENU ------")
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
                    print(f"  DFS from {start}      :", g.dfs(start))
                    comps = g.dfs_all(start)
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
    parser = argparse.ArgumentParser(description="Practical 6(a): DFS Graph Traversal")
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
