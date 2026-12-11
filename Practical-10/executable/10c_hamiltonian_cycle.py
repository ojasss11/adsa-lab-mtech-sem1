"""Practical 10(c): Hamiltonian Cycle (Backtracking).

Aim:
    Find a Hamiltonian Cycle in a graph given by an n x n adjacency matrix
    using recursive backtracking, verifying vertex uniqueness, valid edges,
    and edge closure back to the starting vertex.

Complexity (n = number of vertices):
    time  : O(n!) worst-case search over vertex permutations
    space : O(n) path array, visited set, and recursion stack

Usage:
    python 10c_hamiltonian_cycle.py           # self-check, then interactive menu
    python 10c_hamiltonian_cycle.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import List, Optional, Sequence, Tuple


Matrix = List[List[int]]


def validate_matrix(graph: Sequence[Sequence[int]]) -> None:
    """Validates that graph is a square n x n adjacency matrix."""
    n = len(graph)
    if any(len(row) != n for row in graph):
        raise ValueError("Adjacency matrix must be square (n x n)")


def hamiltonian_cycle(graph: Sequence[Sequence[int]], start: int = 0) -> Optional[List[int]]:
    """Returns a Hamiltonian cycle [start, ..., start], or None if none exists."""
    validate_matrix(graph)
    n = len(graph)
    # A simple cycle covering all vertices requires at least 3 vertices
    if n < 3:
        return None
    if not (0 <= start < n):
        raise ValueError(f"Start vertex {start} out of range 0..{n - 1}")

    # Anchor the cycle at start; track visited vertices in `used` for O(1) checks
    path: List[int] = [-1] * n
    path[0] = start
    used = {start}

    def backtrack(pos: int) -> bool:
        # Base case: all n vertices placed; check edge closing back to start
        if pos == n:
            return graph[path[pos - 1]][start] != 0

        prev = path[pos - 1]
        for vertex in range(n):
            # Prune vertices already in path or lacking an edge from prev
            if vertex not in used and graph[prev][vertex] != 0:
                path[pos] = vertex
                used.add(vertex)
                if backtrack(pos + 1):
                    return True
                # Undo vertex choice on dead end (backtrack)
                used.remove(vertex)
                path[pos] = -1
        return False

    if backtrack(1):
        return path + [start]
    return None


def is_valid_hamiltonian_cycle(
    graph: Sequence[Sequence[int]],
    cycle: Optional[Sequence[int]],
) -> bool:
    """Verifies length n + 1, distinct vertices, valid edges, and start-end closure."""
    validate_matrix(graph)
    n = len(graph)
    if cycle is None or n < 3 or len(cycle) != n + 1:
        return False
    # Verify cycle closure, permutation of 0..n-1, and existence of every edge
    if cycle[0] != cycle[-1]:
        return False
    core = cycle[:-1]
    if len(set(core)) != n or set(core) != set(range(n)):
        return False
    return all(graph[cycle[i]][cycle[i + 1]] != 0 for i in range(n))


def from_edges(num_vertices: int, edges: Sequence[Tuple[int, int]]) -> Matrix:
    """Builds a symmetric n x n adjacency matrix from undirected edges."""
    if num_vertices < 0:
        raise ValueError("Number of vertices cannot be negative")
    mat: Matrix = [[0] * num_vertices for _ in range(num_vertices)]
    # Mark both (u, v) and (v, u) for an undirected adjacency matrix
    for u, v in edges:
        if not (0 <= u < num_vertices and 0 <= v < num_vertices):
            raise ValueError(f"Edge ({u}, {v}) out of range 0..{num_vertices - 1}")
        mat[u][v] = 1
        mat[v][u] = 1
    return mat


def sample_graph() -> Matrix:
    return [
        [0, 1, 0, 1, 0],
        [1, 0, 1, 1, 1],
        [0, 1, 0, 0, 1],
        [1, 1, 0, 0, 1],
        [0, 1, 1, 1, 0],
    ]


def demo() -> None:
    """Deterministic walkthrough of Hamiltonian Cycle search."""
    print("=" * 55)
    print("  PRACTICAL 10(c): HAMILTONIAN CYCLE BACKTRACKING")
    print("=" * 55)

    g = sample_graph()
    print("Sample Graph Adjacency Matrix:")
    for row in g:
        print(" ", row)
    cycle = hamiltonian_cycle(g)
    print("Hamiltonian Cycle:", cycle)

    # Remove edge (2, 4) so vertex 2 has degree 1 -> no Hamiltonian cycle
    unsolvable = [list(row) for row in g]
    unsolvable[2][4] = unsolvable[4][2] = 0
    print("\nAfter removing edge (2, 4) ->", hamiltonian_cycle(unsolvable))


def self_check() -> None:
    """Assert-based tests for cycle validity, unsolvable cases, and random graphs."""
    # Too few vertices for a simple cycle
    assert hamiltonian_cycle([]) is None
    assert hamiltonian_cycle([[0]]) is None
    assert hamiltonian_cycle([[0, 1], [1, 0]]) is None

    # Non-square matrix validation & bad start vertex
    try:
        hamiltonian_cycle([[0, 1], [1]])
        raise AssertionError("Non-square matrix must raise ValueError")
    except ValueError:
        pass
    try:
        hamiltonian_cycle(sample_graph(), start=99)
        raise AssertionError("Invalid start vertex must raise ValueError")
    except ValueError:
        pass

    # Canonical graph
    g = sample_graph()
    cycle = hamiltonian_cycle(g)
    assert cycle == [0, 1, 2, 4, 3, 0]
    assert is_valid_hamiltonian_cycle(g, cycle)

    # Unsolvable: pendant vertex 2 (edge (2,4) removed)
    pendant = [list(row) for row in g]
    pendant[2][4] = pendant[4][2] = 0
    assert hamiltonian_cycle(pendant) is None

    # Disconnected graph
    disc = from_edges(4, [(0, 1), (2, 3)])
    assert hamiltonian_cycle(disc) is None

    # Complete graphs K3..K5 and cycle graph C6
    for n in (3, 4, 5):
        kn = [[0 if i == j else 1 for j in range(n)] for i in range(n)]
        c = hamiltonian_cycle(kn)
        assert is_valid_hamiltonian_cycle(kn, c)

    c6 = from_edges(6, [(i, (i + 1) % 6) for i in range(6)])
    assert is_valid_hamiltonian_cycle(c6, hamiltonian_cycle(c6))

    # Validation catches broken closure or duplicate vertex
    assert is_valid_hamiltonian_cycle(g, [0, 1, 2, 4, 3, 1]) is False
    assert is_valid_hamiltonian_cycle(g, [0, 1, 1, 4, 3, 0]) is False
    assert is_valid_hamiltonian_cycle(g, [0, 2, 1, 4, 3, 0]) is False  # no edge (0,2)

    # Randomized graphs: any found cycle must pass strict verification
    rng = random.Random(42)
    for _ in range(50):
        n = rng.randint(4, 7)
        edges = [
            (u, v)
            for u in range(n)
            for v in range(u + 1, n)
            if rng.random() < 0.55
        ]
        mat = from_edges(n, edges)
        found = hamiltonian_cycle(mat)
        if found is not None:
            assert is_valid_hamiltonian_cycle(mat, found)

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


def _ask_int(prompt: str) -> Optional[int]:
    raw = _ask(prompt)
    if not raw:
        print("  No value entered.")
        return None
    try:
        return int(raw)
    except ValueError:
        print("  Invalid input. Enter an integer.")
        return None


def _ask_edge(prompt: str) -> Optional[Tuple[int, int]]:
    tokens = _ask(prompt).replace(",", " ").split()
    if len(tokens) != 2:
        print("  Please enter two vertex indices (u v), e.g. 0 1")
        return None
    try:
        return int(tokens[0]), int(tokens[1])
    except ValueError:
        print("  Invalid input. Vertices must be integers.")
        return None


def menu() -> None:
    """Interactive Hamiltonian Cycle menu; invalid input never raises."""
    options = [
        "Build Custom Graph (Vertices & Edges)",
        "Load Sample Graph",
        "Find Hamiltonian Cycle",
        "Display Adjacency Matrix",
        "Quick Demo",
        "Exit",
    ]
    graph: Matrix = []
    try:
        while True:
            print("\n------ HAMILTONIAN CYCLE MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                n = _ask_int("Number of vertices (0..n-1): ")
                if n is None or n < 1:
                    if n is not None:
                        print("  Number of vertices must be >= 1.")
                    continue
                m = _ask_int("Number of undirected edges: ")
                if m is None or m < 0:
                    if m is not None:
                        print("  Number of edges cannot be negative.")
                    continue
                edges: List[Tuple[int, int]] = []
                for idx in range(m):
                    edge = _ask_edge(f"  Edge {idx + 1} (u v): ")
                    if edge is None:
                        edges = []
                        break
                    edges.append(edge)
                else:
                    try:
                        graph = from_edges(n, edges)
                        print(f"  Built graph with {n} vertices and {m} edges.")
                    except ValueError as exc:
                        print(f"  Error: {exc}")
            elif choice == "2":
                graph = sample_graph()
                print("  Loaded sample graph (5 vertices).")
            elif choice == "3":
                if not graph:
                    print("  Graph is empty. Build a custom graph or load sample first.")
                    continue
                cycle = hamiltonian_cycle(graph)
                if cycle is None:
                    print("  No Hamiltonian Cycle Exists.")
                else:
                    print("  Hamiltonian Cycle:", cycle)
            elif choice == "4":
                if not graph:
                    print("  Graph is empty.")
                else:
                    for row in graph:
                        print("   ", row)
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
    parser = argparse.ArgumentParser(
        description="Practical 10(c): Hamiltonian Cycle Backtracking"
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
