"""Practical 5(d): Fibonacci Heap.

Aim:
    Implement a Fibonacci Heap using circular doubly-linked root and child
    lists, supporting O(1) amortized insertion and minimum inspection,
    search, union, and extract_min with degree-based consolidation.

Complexity (n = number of elements):
    insert / get_min / union : O(1) amortized (and worst-case) time
    extract_min              : O(log n) amortized time (consolidates roots)
    search                   : O(n) time
    space                    : O(n) nodes with doubly-linked & parent/child pointers

Usage:
    python 5d_fibonacci_heap.py           # self-check, then interactive menu
    python 5d_fibonacci_heap.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import math
import random
from typing import Any, List, Optional


class FibonacciNode:
    # Circular doubly-linked sibling pointers (left/right) plus parent/child/mark fields
    __slots__ = ("key", "degree", "parent", "child", "left", "right", "mark")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.degree: int = 0
        self.parent: Optional["FibonacciNode"] = None
        self.child: Optional["FibonacciNode"] = None
        self.left: "FibonacciNode" = self
        self.right: "FibonacciNode" = self
        self.mark: bool = False


class FibonacciHeap:
    """Min-ordered Fibonacci Heap with lazy insertion and consolidated extract_min."""

    def __init__(self) -> None:
        self.min: Optional[FibonacciNode] = None
        self.n: int = 0

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return self.n

    def is_empty(self) -> bool:
        return self.min is None

    def get_min(self) -> Optional[Any]:
        """Returns the minimum key in O(1), or None if empty."""
        return self.min.key if self.min is not None else None

    def search(self, key: Any) -> bool:
        """Returns True if key exists in any tree of the heap."""
        if self.min is None:
            return False
        return self._search(self.min, key)

    def _search(self, start: FibonacciNode, key: Any) -> bool:
        # Traverse circular sibling ring once, recursing only into subtrees with root < key
        current = start
        while True:
            if current.key == key:
                return True
            if current.key < key and current.child is not None:
                if self._search(current.child, key):
                    return True
            current = current.right
            if current is start:
                return False

    # ---------------- updates ----------------
    def insert(self, key: Any) -> FibonacciNode:
        """Inserts key into the root list in O(1) time."""
        node = FibonacciNode(key)
        # Lazy insert: splice into root ring and update min pointer without consolidating
        if self.min is None:
            self.min = node
        else:
            self._splice_into_root(node)
            if node.key < self.min.key:
                self.min = node
        self.n += 1
        return node

    def union(self, other: "FibonacciHeap") -> "FibonacciHeap":
        """Concatenates two Fibonacci heaps in O(1) time (consumes both)."""
        result = FibonacciHeap()
        if self.min is None:
            result.min, result.n = other.min, other.n
        elif other.min is None:
            result.min, result.n = self.min, self.n
        else:
            # Concatenate the two circular doubly-linked root lists
            self_right = self.min.right
            other_left = other.min.left
            self.min.right = other.min
            other.min.left = self.min
            self_right.left = other_left
            other_left.right = self_right
            result.min = self.min if self.min.key <= other.min.key else other.min
            result.n = self.n + other.n

        # Invalidate consumed input heaps so callers cannot mutate shared nodes
        self.min = None
        self.n = 0
        other.min = None
        other.n = 0
        return result

    def extract_min(self) -> Optional[Any]:
        """Removes and returns the minimum key, consolidating trees by degree."""
        z = self.min
        if z is None:
            return None

        # Promote all children of z to the root list
        if z.child is not None:
            children = self._collect_ring(z.child)
            for child in children:
                child.parent = None
                child.mark = False
                child.left = child
                child.right = child
                self._splice_into_root(child)
            z.child = None

        # Remove z from the root list
        z.left.right = z.right
        z.right.left = z.left
        self.n -= 1

        # Update heap.min or consolidate remaining roots when heap is non-empty
        if z is z.right:
            self.min = None
        else:
            self.min = z.right
            self._consolidate()

        return z.key

    # ---------------- consolidation helpers ----------------
    @staticmethod
    def _collect_ring(start: FibonacciNode) -> List[FibonacciNode]:
        # Snapshot ring nodes before mutating pointers during iteration
        nodes: List[FibonacciNode] = []
        cur = start
        while True:
            nodes.append(cur)
            cur = cur.right
            if cur is start:
                break
        return nodes

    def _splice_into_root(self, node: FibonacciNode) -> None:
        # Insert single node immediately to the right of self.min in the root ring
        assert self.min is not None
        node.left = self.min
        node.right = self.min.right
        self.min.right.left = node
        self.min.right = node

    def _link(self, y: FibonacciNode, x: FibonacciNode) -> None:
        """Makes y a child of x (assuming x.key <= y.key)."""
        # Detach y from its current circular ring
        y.left.right = y.right
        y.right.left = y.left

        # Attach y into x's child ring (clearing mark since y is now a fresh child)
        y.parent = x
        y.mark = False
        if x.child is None:
            x.child = y
            y.left = y
            y.right = y
        else:
            y.left = x.child
            y.right = x.child.right
            x.child.right.left = y
            x.child.right = y
        x.degree += 1

    def _consolidate(self) -> None:
        assert self.min is not None
        # Upper bound on tree degree in an n-node Fibonacci Heap is O(log_phi n)
        max_deg = int(math.log(max(self.n, 1), 1.6180339887)) + 3
        degree_table: List[Optional[FibonacciNode]] = [None] * max_deg

        # Combine root trees of equal degree until every occupied degree is unique
        for w in self._collect_ring(self.min):
            x = w
            d = x.degree
            while True:
                while d >= len(degree_table):
                    degree_table.append(None)
                y = degree_table[d]
                if y is None:
                    break
                # Keep the smaller key as the parent root x
                if x.key > y.key:
                    x, y = y, x
                self._link(y, x)
                degree_table[d] = None
                d += 1
            degree_table[d] = x

        # Rebuild the circular root list and recompute self.min from degree_table
        self.min = None
        for node in degree_table:
            if node is not None:
                node.parent = None
                node.left = node
                node.right = node
                if self.min is None:
                    self.min = node
                else:
                    self._splice_into_root(node)
                    if node.key < self.min.key:
                        self.min = node

    # ---------------- display ----------------
    def _render_tree(self, node: FibonacciNode, level: int, lines: List[str]) -> None:
        lines.append("  " * level + f"{node.key} (deg={node.degree})")
        if node.child is not None:
            for child in self._collect_ring(node.child):
                self._render_tree(child, level + 1, lines)

    def render(self) -> List[str]:
        if self.min is None:
            return []
        roots = self._collect_ring(self.min)
        lines = ["Root list: " + " ".join(str(r.key) for r in roots)]
        for r in roots:
            self._render_tree(r, 0, lines)
        return lines

    def display(self) -> None:
        if self.min is None:
            print("Fibonacci Heap is empty")
            return
        print("Fibonacci Heap:")
        for line in self.render():
            print("  " + line)


def build(values) -> FibonacciHeap:
    h = FibonacciHeap()
    for v in values:
        h.insert(v)
    return h


def _verify_fib_heap(heap: FibonacciHeap, expect_consolidated: bool = False) -> int:
    """Verifies doubly-linked rings, degrees, min pointer, parent links, and heap order."""
    if heap.min is None:
        assert heap.n == 0
        return 0

    visited = 0

    def check_ring(start: FibonacciNode, expected_parent: Optional[FibonacciNode]) -> List[FibonacciNode]:
        nodes: List[FibonacciNode] = []
        cur = start
        # Walk circular doubly-linked ring and verify symmetric left/right links and parent
        while True:
            assert cur.right.left is cur and cur.left.right is cur, "Broken circular link"
            assert cur.parent is expected_parent, "Incorrect parent pointer"
            nodes.append(cur)
            cur = cur.right
            assert len(nodes) <= heap.n + 1, "Cycle without returning to start"
            if cur is start:
                break
        return nodes

    def check_subtree(node: FibonacciNode) -> None:
        nonlocal visited
        visited += 1
        if node.child is None:
            assert node.degree == 0
            return
        children = check_ring(node.child, node)
        assert len(children) == node.degree, f"Degree mismatch at {node.key}"
        for ch in children:
            assert ch.key >= node.key, f"Heap violation: {node.key} > {ch.key}"
            check_subtree(ch)

    roots = check_ring(heap.min, None)
    assert any(r is heap.min for r in roots)
    for r in roots:
        assert heap.min.key <= r.key, f"heap.min {heap.min.key} > root {r.key}"
        check_subtree(r)

    # After extract_min + consolidation, no two root trees may share a degree
    if expect_consolidated:
        degrees = [r.degree for r in roots]
        assert len(degrees) == len(set(degrees)), f"Duplicate root degrees after extract_min: {degrees}"

    assert visited == heap.n, f"Node count mismatch: visited {visited}, expected {heap.n}"
    return visited


def demo() -> None:
    """Deterministic walkthrough of Fibonacci Heap insert, search, and consolidated extract_min."""
    print("=" * 55)
    print("  PRACTICAL 5(d): FIBONACCI HEAP")
    print("=" * 55)

    values = [20, 10, 30, 5, 40, 15]
    h = build(values)
    print("Inserted :", values)
    h.display()
    print("Minimum  :", h.get_min())
    print("Search 30:", "Found" if h.search(30) else "Not Found")
    print("Search 99:", "Found" if h.search(99) else "Not Found")

    print("\nExtracted Minimum:", h.extract_min(), "(triggers consolidation)")
    h.display()


def self_check() -> None:
    """Assert-based tests for empty heap, consolidation, union, and randomized fuzz."""
    # Empty heap edge cases
    empty = FibonacciHeap()
    assert empty.is_empty() and len(empty) == 0
    assert empty.get_min() is None and empty.extract_min() is None
    assert empty.search(5) is False
    assert _verify_fib_heap(empty, expect_consolidated=True) == 0

    # Canonical build and search before consolidation
    sample = build([20, 10, 30, 5, 40, 15])
    assert _verify_fib_heap(sample) == 6
    assert sample.get_min() == 5
    assert all(sample.search(k) for k in (5, 10, 15, 20, 30, 40))
    assert not any(sample.search(k) for k in (0, 12, 99))

    # First extract_min must consolidate root trees to unique degrees
    assert sample.extract_min() == 5
    _verify_fib_heap(sample, expect_consolidated=True)
    drained = [sample.extract_min() for _ in range(len(sample))]
    assert drained == [10, 15, 20, 30, 40]
    assert sample.is_empty() and _verify_fib_heap(sample, expect_consolidated=True) == 0

    # Union of two heaps
    h1 = build([10, 30, 50])
    h2 = build([5, 20, 40, 60])
    merged = h1.union(h2)
    assert _verify_fib_heap(merged) == 7
    assert [merged.extract_min() for _ in range(7)] == [5, 10, 20, 30, 40, 50, 60]

    # Seeded randomized fuzz test against Python heapq
    rng = random.Random(42)
    h = FibonacciHeap()
    ref: List[int] = []
    for _ in range(600):
        did_extract = False
        if rng.random() < 0.6 or not ref:
            val = rng.randint(-100, 100)
            h.insert(val)
            heapq.heappush(ref, val)
        else:
            assert h.extract_min() == heapq.heappop(ref)
            did_extract = True
        _verify_fib_heap(h, expect_consolidated=did_extract)
        assert len(h) == len(ref)
        assert h.get_min() == (ref[0] if ref else None)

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


def _ask_keys(prompt: str) -> Optional[List[int]]:
    tokens = _ask(prompt).replace(",", " ").split()
    if not tokens:
        print("  No value entered.")
        return None
    try:
        return [int(t) for t in tokens]
    except ValueError:
        print("  Invalid input. Values must be integers, e.g. 20 10 30")
        return None


def _display(h: FibonacciHeap) -> None:
    if h.is_empty():
        print("  Fibonacci Heap is empty")
        return
    print(f"  Size={len(h)}  Min={h.get_min()}")
    for line in h.render():
        print("  " + line)


def menu() -> None:
    """Interactive Fibonacci Heap menu; invalid input never raises."""
    options = [
        "Insert",
        "Peek Min",
        "Extract Min",
        "Search",
        "Display",
        "Quick Demo",
        "Exit",
    ]
    h = FibonacciHeap()
    try:
        # Dispatch interactive operations until Exit or EOF/Ctrl+C
        while True:
            print("\n------ FIBONACCI HEAP MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                keys = _ask_keys("Key(s) to insert: ")
                for key in keys or []:
                    h.insert(key)
                    print(f"  {key}: inserted")
            elif choice == "2":
                m = h.get_min()
                print("  Heap is empty." if m is None else f"  Min: {m}")
            elif choice == "3":
                m = h.extract_min()
                print("  Heap is empty." if m is None else f"  Extracted Min: {m}")
            elif choice == "4":
                keys = _ask_keys("Key(s) to search: ")
                for key in keys or []:
                    print(f"  {key}: {'found' if h.search(key) else 'not found'}")
            elif choice == "5":
                _display(h)
            elif choice == "6":
                demo()
            elif choice == "7":
                print("Exiting.")
                return
            else:
                print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    # Parse CLI flag so --demo runs non-interactively
    parser = argparse.ArgumentParser(description="Practical 5(d): Fibonacci Heap")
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
