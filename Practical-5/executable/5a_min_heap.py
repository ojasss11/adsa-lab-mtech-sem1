"""Practical 5(a): Binary Min-Heap.

Aim:
    Implement a binary Min-Heap backed by a dynamic array supporting insertion
    (sift-up), minimum inspection (peek), minimum extraction (sift-down),
    search, and tree/array display.

Complexity (n = number of elements):
    insert / extract_min : O(log n) worst-case time
    get_min (peek)       : O(1) time
    search               : O(n) time
    space                : O(n) array storage, O(1) auxiliary space

Usage:
    python 5a_min_heap.py           # self-check, then interactive menu
    python 5a_min_heap.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import random
from typing import Any, List, Optional


class MinHeap:
    """Array-based binary Min-Heap: heap[parent] <= heap[child]."""

    def __init__(self) -> None:
        # Level-order complete binary tree stored 0-indexed in a flat list
        self.heap: List[Any] = []

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return len(self.heap)

    def is_empty(self) -> bool:
        return not self.heap

    def get_min(self) -> Optional[Any]:
        """Returns the smallest key without removing it, or None if empty."""
        return self.heap[0] if self.heap else None

    def search(self, value: Any) -> bool:
        """Returns True if value is present in the heap."""
        return value in self.heap

    # ---------------- updates ----------------
    def insert(self, value: Any) -> None:
        """Inserts value and restores the min-heap property via sift-up."""
        # Place new element at the next leaf slot, then bubble it up
        self.heap.append(value)
        self._heapify_up(len(self.heap) - 1)

    def delete_min(self) -> Optional[Any]:
        """Removes and returns the smallest key, or None if empty."""
        if not self.heap:
            return None
        minimum = self.heap[0]
        # Move the last leaf to the root and sift it down to restore heap order
        last = self.heap.pop()
        if self.heap:
            self.heap[0] = last
            self._heapify_down(0)
        return minimum

    extract_min = delete_min

    # ---------------- internal helpers ----------------
    def _heapify_up(self, index: int) -> None:
        # Swap with parent while current key violates min-heap order (child < parent)
        while index > 0:
            parent = (index - 1) // 2
            if self.heap[index] < self.heap[parent]:
                self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
                index = parent
            else:
                break

    def _heapify_down(self, index: int) -> None:
        n = len(self.heap)
        # Repeatedly swap with the smaller child until node <= both children
        while True:
            smallest = index
            left = 2 * index + 1
            right = 2 * index + 2
            if left < n and self.heap[left] < self.heap[smallest]:
                smallest = left
            if right < n and self.heap[right] < self.heap[smallest]:
                smallest = right
            if smallest != index:
                self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
                index = smallest
            else:
                break

    # ---------------- display ----------------
    def render(self) -> List[str]:
        """Sideways binary tree view (right subtree on top, left below)."""
        lines: List[str] = []

        def walk(idx: int, depth: int) -> None:
            if idx >= len(self.heap):
                return
            # Reverse inorder (right, root, left) prints tree sideways
            walk(2 * idx + 2, depth + 1)
            lines.append("    " * depth + str(self.heap[idx]))
            walk(2 * idx + 1, depth + 1)

        walk(0, 0)
        return lines

    def display(self) -> None:
        if not self.heap:
            print("Min Heap is empty")
            return
        print("Min Heap (array):", self.heap)
        print("Tree (sideways):")
        for line in self.render():
            print("  " + line)


def build(values) -> MinHeap:
    h = MinHeap()
    for v in values:
        h.insert(v)
    return h


def _verify_min_heap(h: MinHeap) -> None:
    """Asserts parent <= child for every node in the heap array."""
    n = len(h.heap)
    # Check min-heap invariant against both children for every internal node
    for i in range(n):
        left = 2 * i + 1
        right = 2 * i + 2
        if left < n:
            assert h.heap[i] <= h.heap[left], f"MinHeap violation at {i} -> {left}"
        if right < n:
            assert h.heap[i] <= h.heap[right], f"MinHeap violation at {i} -> {right}"


def demo() -> None:
    """Deterministic walkthrough of Min-Heap operations."""
    print("=" * 55)
    print("  PRACTICAL 5(a): BINARY MIN-HEAP")
    print("=" * 55)

    values = [20, 10, 30, 5, 40, 15]
    h = build(values)
    print("Inserted :", values)
    h.display()
    print("Peek Min :", h.get_min())
    print("Search 30:", "Found" if h.search(30) else "Not Found")
    print("Search 99:", "Found" if h.search(99) else "Not Found")
    print("\nExtracted Minimum:", h.extract_min())
    h.display()


def self_check() -> None:
    """Assert-based tests for empty heap, duplicates, ordering, and randomized fuzz."""
    # Empty heap edge cases
    empty = MinHeap()
    assert empty.is_empty() and len(empty) == 0
    assert empty.get_min() is None and empty.extract_min() is None
    assert empty.search(10) is False
    _verify_min_heap(empty)

    # Canonical build, search, and sorted extraction
    sample = build([20, 10, 30, 5, 40, 15])
    _verify_min_heap(sample)
    assert sample.get_min() == 5 and len(sample) == 6
    assert sample.search(30) is True and sample.search(99) is False
    drained = [sample.extract_min() for _ in range(len(sample))]
    assert drained == [5, 10, 15, 20, 30, 40]
    assert sample.is_empty() and sample.extract_min() is None

    # Duplicates and negative numbers
    dups = build([5, -3, 5, 0, -3, 2, -10])
    _verify_min_heap(dups)
    assert [dups.extract_min() for _ in range(len(dups))] == [-10, -3, -3, 0, 2, 5, 5]

    # Seeded randomized fuzz test against Python heapq
    rng = random.Random(42)
    h = MinHeap()
    ref: List[int] = []
    for _ in range(1000):
        if rng.random() < 0.6 or not ref:
            val = rng.randint(-100, 100)
            h.insert(val)
            heapq.heappush(ref, val)
        else:
            assert h.extract_min() == heapq.heappop(ref)
        _verify_min_heap(h)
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


def _display(h: MinHeap) -> None:
    if h.is_empty():
        print("  Min Heap is empty")
        return
    print(f"  Size={len(h)}  Min={h.get_min()}  Array={h.heap}")
    print("  Tree (sideways, right on top, left below):")
    for line in h.render():
        print("    " + line)


def menu() -> None:
    """Interactive Min-Heap menu; invalid input never raises."""
    options = [
        "Insert",
        "Peek Min",
        "Extract Min",
        "Search",
        "Display",
        "Quick Demo",
        "Exit",
    ]
    h = MinHeap()
    try:
        # Dispatch interactive operations until Exit or EOF/Ctrl+C
        while True:
            print("\n------ MIN-HEAP MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                keys = _ask_keys("Value(s) to insert: ")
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
                keys = _ask_keys("Value(s) to search: ")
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
    parser = argparse.ArgumentParser(description="Practical 5(a): Binary Min-Heap")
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
