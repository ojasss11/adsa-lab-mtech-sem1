"""Practical 5(b): Binary Max-Heap.

Aim:
    Implement a binary Max-Heap backed by a dynamic array supporting insertion
    (sift-up), maximum inspection (peek), maximum extraction (sift-down),
    search, and tree/array display.

Complexity (n = number of elements):
    insert / extract_max : O(log n) worst-case time
    get_max (peek)       : O(1) time
    search               : O(n) time
    space                : O(n) array storage, O(1) auxiliary space

Usage:
    python 5b_max_heap.py           # self-check, then interactive menu
    python 5b_max_heap.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import random
from typing import Any, List, Optional


class MaxHeap:
    """Array-based binary Max-Heap: heap[parent] >= heap[child]."""

    def __init__(self) -> None:
        # Level-order complete binary tree stored 0-indexed in a flat list
        self.heap: List[Any] = []

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return len(self.heap)

    def is_empty(self) -> bool:
        return not self.heap

    def get_max(self) -> Optional[Any]:
        """Returns the largest key without removing it, or None if empty."""
        return self.heap[0] if self.heap else None

    def search(self, value: Any) -> bool:
        """Returns True if value is present in the heap."""
        return value in self.heap

    # ---------------- updates ----------------
    def insert(self, value: Any) -> None:
        """Inserts value and restores the max-heap property via sift-up."""
        # Append new element at the end of the array, then bubble it up
        self.heap.append(value)
        self._heapify_up(len(self.heap) - 1)

    def delete_max(self) -> Optional[Any]:
        """Removes and returns the largest key, or None if empty."""
        if not self.heap:
            return None
        maximum = self.heap[0]
        # Replace root with the last leaf and sift down to restore max-heap order
        last = self.heap.pop()
        if self.heap:
            self.heap[0] = last
            self._heapify_down(0)
        return maximum

    extract_max = delete_max

    # ---------------- internal helpers ----------------
    def _heapify_up(self, index: int) -> None:
        # Swap with parent while current key violates max-heap order (child > parent)
        while index > 0:
            parent = (index - 1) // 2
            if self.heap[index] > self.heap[parent]:
                self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
                index = parent
            else:
                break

    def _heapify_down(self, index: int) -> None:
        n = len(self.heap)
        # Repeatedly swap with the larger child until node >= both children
        while True:
            largest = index
            left = 2 * index + 1
            right = 2 * index + 2
            if left < n and self.heap[left] > self.heap[largest]:
                largest = left
            if right < n and self.heap[right] > self.heap[largest]:
                largest = right
            if largest != index:
                self.heap[index], self.heap[largest] = self.heap[largest], self.heap[index]
                index = largest
            else:
                break

    # ---------------- display ----------------
    def render(self) -> List[str]:
        """Sideways binary tree view (right subtree on top, left below)."""
        lines: List[str] = []

        def walk(idx: int, depth: int) -> None:
            if idx >= len(self.heap):
                return
            # Reverse inorder (right, root, left) renders the tree sideways
            walk(2 * idx + 2, depth + 1)
            lines.append("    " * depth + str(self.heap[idx]))
            walk(2 * idx + 1, depth + 1)

        walk(0, 0)
        return lines

    def display(self) -> None:
        if not self.heap:
            print("Max Heap is empty")
            return
        print("Max Heap (array):", self.heap)
        print("Tree (sideways):")
        for line in self.render():
            print("  " + line)


def build(values) -> MaxHeap:
    h = MaxHeap()
    for v in values:
        h.insert(v)
    return h


def _verify_max_heap(h: MaxHeap) -> None:
    """Asserts parent >= child for every node in the heap array."""
    n = len(h.heap)
    # Check max-heap invariant against both children for every internal node
    for i in range(n):
        left = 2 * i + 1
        right = 2 * i + 2
        if left < n:
            assert h.heap[i] >= h.heap[left], f"MaxHeap violation at {i} -> {left}"
        if right < n:
            assert h.heap[i] >= h.heap[right], f"MaxHeap violation at {i} -> {right}"


def demo() -> None:
    """Deterministic walkthrough of Max-Heap operations."""
    print("=" * 55)
    print("  PRACTICAL 5(b): BINARY MAX-HEAP")
    print("=" * 55)

    values = [20, 10, 30, 5, 40, 15]
    h = build(values)
    print("Inserted :", values)
    h.display()
    print("Peek Max :", h.get_max())
    print("Search 20:", "Found" if h.search(20) else "Not Found")
    print("Search 99:", "Found" if h.search(99) else "Not Found")
    print("\nExtracted Maximum:", h.extract_max())
    h.display()


def self_check() -> None:
    """Assert-based tests for empty heap, duplicates, ordering, and randomized fuzz."""
    # Empty heap edge cases
    empty = MaxHeap()
    assert empty.is_empty() and len(empty) == 0
    assert empty.get_max() is None and empty.extract_max() is None
    assert empty.search(10) is False
    _verify_max_heap(empty)

    # Canonical build, search, and descending extraction
    sample = build([20, 10, 30, 5, 40, 15])
    _verify_max_heap(sample)
    assert sample.get_max() == 40 and len(sample) == 6
    assert sample.search(20) is True and sample.search(99) is False
    drained = [sample.extract_max() for _ in range(len(sample))]
    assert drained == [40, 30, 20, 15, 10, 5]
    assert sample.is_empty() and sample.extract_max() is None

    # Duplicates and negative numbers
    dups = build([5, -3, 5, 0, -3, 2, -10])
    _verify_max_heap(dups)
    assert [dups.extract_max() for _ in range(len(dups))] == [5, 5, 2, 0, -3, -3, -10]

    # Seeded randomized fuzz test against negated Python heapq
    rng = random.Random(42)
    h = MaxHeap()
    ref: List[int] = []
    for _ in range(1000):
        if rng.random() < 0.6 or not ref:
            val = rng.randint(-100, 100)
            h.insert(val)
            heapq.heappush(ref, -val)
        else:
            assert h.extract_max() == -heapq.heappop(ref)
        _verify_max_heap(h)
        assert len(h) == len(ref)
        assert h.get_max() == (-ref[0] if ref else None)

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


def _display(h: MaxHeap) -> None:
    if h.is_empty():
        print("  Max Heap is empty")
        return
    print(f"  Size={len(h)}  Max={h.get_max()}  Array={h.heap}")
    print("  Tree (sideways, right on top, left below):")
    for line in h.render():
        print("    " + line)


def menu() -> None:
    """Interactive Max-Heap menu; invalid input never raises."""
    options = [
        "Insert",
        "Peek Max",
        "Extract Max",
        "Search",
        "Display",
        "Quick Demo",
        "Exit",
    ]
    h = MaxHeap()
    try:
        # Dispatch interactive operations until Exit or EOF/Ctrl+C
        while True:
            print("\n------ MAX-HEAP MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                keys = _ask_keys("Value(s) to insert: ")
                for key in keys or []:
                    h.insert(key)
                    print(f"  {key}: inserted")
            elif choice == "2":
                m = h.get_max()
                print("  Heap is empty." if m is None else f"  Max: {m}")
            elif choice == "3":
                m = h.extract_max()
                print("  Heap is empty." if m is None else f"  Extracted Max: {m}")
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
    parser = argparse.ArgumentParser(description="Practical 5(b): Binary Max-Heap")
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
