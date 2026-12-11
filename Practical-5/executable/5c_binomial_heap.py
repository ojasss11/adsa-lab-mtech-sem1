"""Practical 5(c): Binomial Heap.

Aim:
    Implement a Binomial Heap (a forest of degree-ordered Binomial Trees B_k)
    supporting insertion, union (merge), minimum inspection (get_min),
    minimum extraction (extract_min), key search, and structured tree display.

Complexity (n = number of elements):
    insert / union / extract_min / get_min : O(log n) worst-case time
    search                                 : O(n) time
    space                                  : O(n) nodes

Usage:
    python 5c_binomial_heap.py           # self-check, then interactive menu
    python 5c_binomial_heap.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import random
from typing import Any, List, Optional


class BinomialNode:
    # Left-child, right-sibling representation for Binomial Trees B_k
    __slots__ = ("key", "degree", "parent", "child", "sibling")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.degree: int = 0
        self.parent: Optional["BinomialNode"] = None
        self.child: Optional["BinomialNode"] = None
        self.sibling: Optional["BinomialNode"] = None


class BinomialHeap:
    """Min-ordered Binomial Heap storing at most one B_k tree per degree k."""

    def __init__(self) -> None:
        self.head: Optional[BinomialNode] = None
        self._size: int = 0

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.head is None

    def get_min(self) -> Optional[Any]:
        """Returns the smallest key across all root trees, or None if empty."""
        if self.head is None:
            return None
        # Scan the O(log n) root list since roots are ordered by degree, not key
        minimum = self.head
        current = self.head.sibling
        while current is not None:
            if current.key < minimum.key:
                minimum = current
            current = current.sibling
        return minimum.key

    def search(self, key: Any) -> bool:
        """Returns True if key exists in any Binomial Tree of the heap."""
        def scan(node: Optional[BinomialNode]) -> bool:
            while node is not None:
                if node.key == key:
                    return True
                # Prune subtree when node.key > key because children are >= parent (min-heap)
                if node.key < key and node.child is not None and scan(node.child):
                    return True
                node = node.sibling
            return False

        return scan(self.head)

    # ---------------- structural & update operations ----------------
    def link(self, y: BinomialNode, z: BinomialNode) -> None:
        """Links tree rooted at y as the leftmost child of tree rooted at z."""
        # Attach y at the front of z's child list so children stay in decreasing degree order
        y.parent = z
        y.sibling = z.child
        z.child = y
        z.degree += 1

    def merge_root_lists(self, other: "BinomialHeap") -> Optional[BinomialNode]:
        """Merges two degree-sorted root lists into one non-decreasing list."""
        new_head: Optional[BinomialNode] = None
        tail: Optional[BinomialNode] = None
        h1 = self.head
        h2 = other.head

        # Two-pointer merge of both root lists ordered by non-decreasing degree
        while h1 is not None and h2 is not None:
            if h1.degree <= h2.degree:
                node = h1
                h1 = h1.sibling
            else:
                node = h2
                h2 = h2.sibling

            if new_head is None:
                new_head = node
                tail = node
            else:
                assert tail is not None
                tail.sibling = node
                tail = node

        # Append whichever root list still has remaining trees
        remaining = h1 if h1 is not None else h2
        if tail is not None:
            tail.sibling = remaining
        else:
            new_head = remaining
        return new_head

    def union(self, other: "BinomialHeap") -> "BinomialHeap":
        """Merges self and other into a valid BinomialHeap (consumes both)."""
        result = BinomialHeap()
        # Step 1: Merge root lists in non-decreasing degree order (transfers ownership)
        result.head = self.merge_root_lists(other)
        result._size = self._size + other._size
        self.head = None
        other.head = None
        self._size = 0
        other._size = 0

        if result.head is None:
            return result

        # Step 2: Consolidate equal-degree adjacent roots (analogous to binary addition)
        prev: Optional[BinomialNode] = None
        curr = result.head
        next_node = curr.sibling

        while next_node is not None:
            # Case 1 & 2: Degrees differ, or three consecutive roots share degree -> advance
            if (
                curr.degree != next_node.degree
                or (next_node.sibling is not None and next_node.sibling.degree == curr.degree)
            ):
                prev = curr
                curr = next_node
            # Case 3: curr has smaller key -> make next_node a child of curr
            elif curr.key <= next_node.key:
                curr.sibling = next_node.sibling
                result.link(next_node, curr)
            # Case 4: next_node has smaller key -> make curr a child of next_node
            else:
                if prev is None:
                    result.head = next_node
                else:
                    prev.sibling = next_node
                result.link(curr, next_node)
                curr = next_node
            next_node = curr.sibling

        return result

    def insert(self, key: Any) -> None:
        """Inserts key by uniting with a single-node BinomialHeap."""
        # Wrap key in a B_0 tree and union into self
        new_heap = BinomialHeap()
        new_heap.head = BinomialNode(key)
        new_heap._size = 1
        merged = self.union(new_heap)
        self.head = merged.head
        self._size = merged._size

    def extract_min(self) -> Optional[Any]:
        """Removes and returns the minimum key, or None if the heap is empty."""
        if self.head is None:
            return None

        # Locate minimum root and its predecessor in the root list
        min_prev: Optional[BinomialNode] = None
        min_node = self.head
        prev: Optional[BinomialNode] = None
        curr: Optional[BinomialNode] = self.head
        while curr is not None:
            if curr.key < min_node.key:
                min_node = curr
                min_prev = prev
            prev = curr
            curr = curr.sibling

        # Unlink min_node from the root list
        if min_prev is None:
            self.head = min_node.sibling
        else:
            min_prev.sibling = min_node.sibling

        # Reverse min_node's children so degrees become strictly increasing
        rev_head: Optional[BinomialNode] = None
        child = min_node.child
        while child is not None:
            nxt = child.sibling
            child.parent = None
            child.sibling = rev_head
            rev_head = child
            child = nxt

        # Re-insert promoted children (2^k - 1 nodes) via union
        child_heap = BinomialHeap()
        child_heap.head = rev_head
        child_heap._size = (1 << min_node.degree) - 1
        self._size -= 1 << min_node.degree

        merged = self.union(child_heap)
        self.head = merged.head
        self._size = merged._size
        return min_node.key

    # ---------------- display ----------------
    def _render_tree(self, node: Optional[BinomialNode], level: int, lines: List[str]) -> None:
        if node is None:
            return
        lines.append("  " * level + str(node.key))
        child = node.child
        while child is not None:
            self._render_tree(child, level + 1, lines)
            child = child.sibling

    def render(self) -> List[str]:
        lines: List[str] = []
        current = self.head
        while current is not None:
            lines.append(f"B{current.degree} Tree:")
            self._render_tree(current, 0, lines)
            current = current.sibling
        return lines

    def display(self) -> None:
        if self.head is None:
            print("Binomial Heap is empty")
            return
        print("Binomial Heap:")
        for line in self.render():
            print(line)


def build(values) -> BinomialHeap:
    h = BinomialHeap()
    for v in values:
        h.insert(v)
    return h


def _verify_binomial_heap(heap: BinomialHeap) -> int:
    """Verifies degree ordering, B_k structure (2^k nodes), parent links, and min-heap."""
    def check_tree(node: BinomialNode, expected_parent: Optional[BinomialNode]) -> int:
        assert node.parent is expected_parent
        count = 1
        children: List[BinomialNode] = []
        c = node.child
        # Collect children and verify min-heap ordering against parent
        while c is not None:
            children.append(c)
            assert c.key >= node.key, f"Heap violation: parent {node.key} > child {c.key}"
            c = c.sibling
        assert len(children) == node.degree
        # In a B_k tree, children must have degrees k-1, k-2, ..., 0 and total 2^k nodes
        for idx, ch in enumerate(children):
            assert ch.degree == node.degree - 1 - idx
            count += check_tree(ch, node)
        assert count == (1 << node.degree)
        return count

    total = 0
    prev_deg = -1
    root = heap.head
    # Root list must have strictly increasing degrees
    while root is not None:
        assert root.degree > prev_deg, f"Root degrees not strictly increasing: {prev_deg}, {root.degree}"
        prev_deg = root.degree
        total += check_tree(root, None)
        root = root.sibling
    assert total == len(heap)
    return total


def demo() -> None:
    """Deterministic walkthrough of Binomial Heap insert, display, search, and extract_min."""
    print("=" * 55)
    print("  PRACTICAL 5(c): BINOMIAL HEAP")
    print("=" * 55)

    values = [20, 10, 30, 5, 40, 15]
    h = build(values)
    print("Inserted :", values)
    h.display()
    print("Minimum  :", h.get_min())
    print("Search 30:", "Found" if h.search(30) else "Not Found")
    print("Search 99:", "Found" if h.search(99) else "Not Found")
    print("\nExtracted Minimum:", h.extract_min())
    h.display()


def self_check() -> None:
    """Assert-based invariant checks across empty, canonical, union, and fuzz workloads."""
    # Empty heap edge cases
    empty = BinomialHeap()
    assert empty.is_empty() and len(empty) == 0
    assert empty.get_min() is None and empty.extract_min() is None
    assert empty.search(5) is False
    assert _verify_binomial_heap(empty) == 0

    # Canonical build, search, and full drain
    sample = build([20, 10, 30, 5, 40, 15])
    assert _verify_binomial_heap(sample) == 6
    assert sample.get_min() == 5
    assert all(sample.search(k) for k in (5, 10, 15, 20, 30, 40))
    assert not any(sample.search(k) for k in (0, 12, 99))
    assert [sample.extract_min() for _ in range(len(sample))] == [5, 10, 15, 20, 30, 40]
    assert sample.is_empty() and _verify_binomial_heap(sample) == 0

    # Union of two non-empty heaps
    h1 = build([10, 30, 50])
    h2 = build([5, 20, 40, 60])
    merged = h1.union(h2)
    assert _verify_binomial_heap(merged) == 7
    assert [merged.extract_min() for _ in range(7)] == [5, 10, 20, 30, 40, 50, 60]

    # Seeded randomized fuzz test against Python heapq
    rng = random.Random(42)
    h = BinomialHeap()
    ref: List[int] = []
    for _ in range(600):
        if rng.random() < 0.6 or not ref:
            val = rng.randint(-100, 100)
            h.insert(val)
            heapq.heappush(ref, val)
        else:
            assert h.extract_min() == heapq.heappop(ref)
        _verify_binomial_heap(h)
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


def _display(h: BinomialHeap) -> None:
    if h.is_empty():
        print("  Binomial Heap is empty")
        return
    print(f"  Size={len(h)}  Min={h.get_min()}")
    for line in h.render():
        print("  " + line)


def menu() -> None:
    """Interactive Binomial Heap menu; invalid input never raises."""
    options = [
        "Insert",
        "Peek Min",
        "Extract Min",
        "Search",
        "Display",
        "Quick Demo",
        "Exit",
    ]
    h = BinomialHeap()
    try:
        # Dispatch interactive operations until Exit or EOF/Ctrl+C
        while True:
            print("\n------ BINOMIAL HEAP MENU ------")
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
    parser = argparse.ArgumentParser(description="Practical 5(c): Binomial Heap")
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
