"""Practical 4(b): B+ Tree.

Aim:
    Implement a B+ Tree of order m (m >= 3) where all data keys reside in
    linked leaf nodes, internal nodes store routing separator keys, duplicate
    keys are rejected, and range/sequential scans traverse the leaf chain.

Complexity (n = number of keys, m = order >= 3):
    search / insert : O(m * log_m n) = O(log n) for fixed m
    leaf traversal  : O(n) across linked leaves (no tree recursion)
    space           : O(n) for nodes + leaf next pointers

Usage:
    python 4b_b_plus_tree.py           # self-check, then interactive menu
    python 4b_b_plus_tree.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import Any, List, Optional


class BPlusTreeNode:
    # Compact node layout: leaf flag, keys, child pointers, and leaf-chain link
    __slots__ = ("leaf", "keys", "children", "next")

    def __init__(self, leaf: bool = False) -> None:
        self.leaf: bool = leaf
        self.keys: List[Any] = []
        self.children: List["BPlusTreeNode"] = []
        self.next: Optional["BPlusTreeNode"] = None


class BPlusTree:
    """B+ Tree of order m (m >= 3) with linked leaf nodes and unique keys."""

    def __init__(self, order: int = 4) -> None:
        # Order m >= 3 ensures each node holds at most m - 1 keys and splits cleanly
        if order < 3:
            raise ValueError("Order must be at least 3")
        self.root: BPlusTreeNode = BPlusTreeNode(True)
        self.order: int = order

    # ---------------- queries ----------------
    def search(self, key: Any) -> bool:
        """Returns True if key exists in a leaf node, False otherwise."""
        node = self.root
        # Internal nodes use >= so keys equal to a separator route to its right child
        while not node.leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            node = node.children[i]
        # All data keys reside exclusively in leaf nodes
        return key in node.keys

    def height(self) -> int:
        """Number of levels: 1 for a single root node (even when empty)."""
        levels = 1
        node = self.root
        # Every leaf sits at the same depth, so descending leftmost children gives height
        while not node.leaf:
            levels += 1
            node = node.children[0]
        return levels

    def all_keys(self) -> List[Any]:
        """Returns all keys in ascending order by scanning the leaf chain."""
        return [k for leaf in self.leaf_traversal() for k in leaf]

    # ---------------- updates ----------------
    def split_child(self, parent: BPlusTreeNode, index: int) -> None:
        """Splits full child parent.children[index] (order - 1 keys)."""
        child = parent.children[index]
        new_child = BPlusTreeNode(child.leaf)

        if child.leaf:
            # Leaf split copies (not moves) first key of right half up as routing separator
            mid = len(child.keys) // 2
            new_child.keys = child.keys[mid:]
            child.keys = child.keys[:mid]
            # Splice new_child into the singly-linked leaf chain
            new_child.next = child.next
            child.next = new_child
            parent.keys.insert(index, new_child.keys[0])
            parent.children.insert(index + 1, new_child)
        else:
            # Internal split promotes median key upward and excludes it from both halves
            mid = len(child.keys) // 2
            middle_key = child.keys[mid]
            new_child.keys = child.keys[mid + 1 :]
            child.keys = child.keys[:mid]
            # Distribute child pointers around mid + 1
            new_child.children = child.children[mid + 1 :]
            child.children = child.children[: mid + 1]
            parent.keys.insert(index, middle_key)
            parent.children.insert(index + 1, new_child)

    def insert(self, key: Any) -> bool:
        """Inserts key; returns False if it is already present (duplicate)."""
        # Reject duplicates up front before any structural splits occur
        if self.search(key):
            return False

        root = self.root
        # Split full root pre-emptively to grow tree height by 1
        if len(root.keys) == self.order - 1:
            new_root = BPlusTreeNode(False)
            self.root = new_root
            new_root.children.append(root)
            self.split_child(new_root, 0)
            self.insert_non_full(new_root, key)
        else:
            self.insert_non_full(root, key)
        return True

    def insert_non_full(self, node: BPlusTreeNode, key: Any) -> None:
        if node.leaf:
            # Node has capacity (< order - 1); insert and keep leaf keys sorted
            node.keys.append(key)
            node.keys.sort()
        else:
            # Locate child index for key from right to left
            i = len(node.keys) - 1
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            # Pre-emptively split full child before descending
            if len(node.children[i].keys) == self.order - 1:
                self.split_child(node, i)
                # Use >= because B+ separators mark the lower bound of the right child
                if key >= node.keys[i]:
                    i += 1
            self.insert_non_full(node.children[i], key)

    # ---------------- traversals & display ----------------
    def leaf_traversal(self) -> List[List[Any]]:
        """Returns the key list of every leaf node from left to right."""
        node = self.root
        # Walk down to the leftmost leaf, then follow .next pointers sequentially
        while not node.leaf:
            node = node.children[0]

        leaves: List[List[Any]] = []
        while node is not None:
            leaves.append(node.keys)
            node = node.next
        return leaves

    def render(self, node: Optional[BPlusTreeNode] = None, level: int = 0) -> List[str]:
        """Returns indented lines distinguishing Internal routing nodes and Leaf nodes."""
        if node is None:
            node = self.root
        if node.leaf:
            return ["    " * level + "Leaf " + str(node.keys)]
        lines = ["    " * level + "Internal " + str(node.keys)]
        for child in node.children:
            lines.extend(self.render(child, level + 1))
        return lines

    def display_tree(self, node: Optional[BPlusTreeNode] = None, level: int = 0) -> None:
        for line in self.render(node, level):
            print(line)


def build(order: int, values) -> BPlusTree:
    tree = BPlusTree(order)
    for v in values:
        tree.insert(v)
    return tree


def _structure(node: BPlusTreeNode) -> list:
    """Nested-list snapshot of the tree: [keys, [child snapshots]]."""
    if node.leaf:
        return [node.keys]
    return [node.keys, [_structure(c) for c in node.children]]


def _is_valid_bplus(tree: BPlusTree) -> bool:
    """Checks node limits, sorted keys, separator ranges, leaf depth, and leaf links."""
    leaf_depths = set()
    walked_leaves: List[BPlusTreeNode] = []

    def walk(node: BPlusTreeNode, depth: int, low: Any, high: Any) -> bool:
        # Check capacity, sortedness, uniqueness, and half-open [low, high) key bounds
        if len(node.keys) > tree.order - 1 or node.keys != sorted(node.keys):
            return False
        if len(set(node.keys)) != len(node.keys):
            return False
        if any((low is not None and k < low) or (high is not None and k >= high) for k in node.keys):
            return False
        if node.leaf:
            leaf_depths.add(depth)
            walked_leaves.append(node)
            return True
        if len(node.children) != len(node.keys) + 1:
            return False
        bounds = [low] + node.keys + [high]
        return all(
            walk(c, depth + 1, bounds[i], bounds[i + 1])
            for i, c in enumerate(node.children)
        )

    # Confirm valid structure and uniform leaf depth before checking leaf links
    if not walk(tree.root, 0, None, None) or len(leaf_depths) != 1:
        return False

    # Verify the linked-leaf chain matches left-to-right tree leaves with no cycles
    linked: List[BPlusTreeNode] = []
    cur: Optional[BPlusTreeNode] = walked_leaves[0]
    while cur is not None:
        linked.append(cur)
        if len(linked) > len(walked_leaves):
            return False
        cur = cur.next
    return linked == walked_leaves


def demo() -> None:
    """Deterministic walkthrough of B+ Tree insertion, structure, leaf scan, and search."""
    print("=" * 55)
    print("  PRACTICAL 4(b): B+ TREE (order=4)")
    print("=" * 55)

    values = [10, 20, 5, 6, 12, 30, 7, 17, 25, 40]
    bplus = build(4, values)
    print("Inserted values :", values)
    print("\nB+ Tree Structure:")
    bplus.display_tree()

    print("\nB+ Tree Leaf Traversal:")
    print(" -> ".join(str(leaf) for leaf in bplus.leaf_traversal()) + " -> None")
    print("All keys (sorted):", bplus.all_keys())

    for key in (25, 11):
        status = "found" if bplus.search(key) else "not found"
        print(f"search({key}) -> {status}")
    print("insert(25) duplicate ->", bplus.insert(25))


def self_check() -> None:
    """Assert-based invariant checks matching and extending audited notebook tests."""
    # Test 1: empty tree (order=4)
    empty = BPlusTree(4)
    assert empty.leaf_traversal() == [[]]
    assert empty.all_keys() == []
    assert empty.search(5) is False
    assert _is_valid_bplus(empty)

    # Test 2: canonical sample values (order=4)
    sample = build(4, [10, 20, 5, 6, 12, 30, 7, 17, 25, 40])
    assert _structure(sample.root) == [
        [12],
        [
            [[10], [[[5, 6, 7]], [[10]]]],
            [[20, 25], [[[12, 17]], [[20]], [[25, 30, 40]]]],
        ],
    ]
    assert sample.leaf_traversal() == [[5, 6, 7], [10], [12, 17], [20], [25, 30, 40]]
    assert sample.all_keys() == [5, 6, 7, 10, 12, 17, 20, 25, 30, 40]
    assert [sample.search(k) for k in (5, 12, 25, 40)] == [True, True, True, True]
    assert [sample.search(k) for k in (1, 11, 26, 99)] == [False, False, False, False]
    assert _is_valid_bplus(sample)

    # Test 3: ascending inserts 1..20 (order=3) force repeated splits
    ascending = build(3, list(range(1, 21)))
    assert ascending.all_keys() == list(range(1, 21))
    assert all(ascending.search(k) for k in range(1, 21))
    assert [ascending.search(0), ascending.search(21)] == [False, False]
    assert _is_valid_bplus(ascending)

    # Test 4: descending inserts 15..1 (order=5)
    descending = build(5, list(range(15, 0, -1)))
    assert descending.all_keys() == list(range(1, 16))
    assert _is_valid_bplus(descending)

    # Test 5: duplicate keys are rejected
    dups = BPlusTree(3)
    inserted = [dups.insert(k) for k in (5, 3, 5, 1, 5, 3, 4, 4)]
    assert inserted == [True, True, False, True, False, False, True, False]
    assert dups.all_keys() == [1, 3, 4, 5]
    assert _is_valid_bplus(dups)

    # Test 6: invalid order 2 raises ValueError
    try:
        BPlusTree(2)
        raise AssertionError("BPlusTree(2) must raise ValueError")
    except ValueError:
        pass

    # Test 7: seeded randomized insert fuzz tests for orders 3, 4, and 5
    rng = random.Random(42)
    for order in (3, 4, 5):
        fuzz = BPlusTree(order)
        reference = set()
        for _ in range(250):
            key = rng.randint(0, 120)
            ok = fuzz.insert(key)
            assert ok == (key not in reference)
            reference.add(key)
            assert _is_valid_bplus(fuzz)
        assert fuzz.all_keys() == sorted(reference)
        assert all(fuzz.search(k) for k in reference)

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
    """Reads one or more integers separated by spaces/commas; None if invalid."""
    tokens = _ask(prompt).replace(",", " ").split()
    if not tokens:
        print("  No value entered.")
        return None
    try:
        return [int(t) for t in tokens]
    except ValueError:
        print("  Invalid input. Keys must be integers, e.g. 10 20 5")
        return None


def _ask_order(default: int = 4) -> int:
    while True:
        raw = _ask(f"Enter B+ Tree order (default {default}): ")
        if raw == "":
            return default
        try:
            order = int(raw)
            if order >= 3:
                return order
        except ValueError:
            pass
        print("  Invalid order. Enter an integer >= 3 (or press Enter for 4).")


def _display(tree: BPlusTree) -> None:
    keys = tree.all_keys()
    print(f"  Order={tree.order}  Keys={len(keys)}  Height={tree.height()}")
    if not keys:
        print("  Tree is empty: Leaf []")
        return
    print("  B+ Tree Structure:")
    for line in tree.render():
        print("    " + line)


def menu() -> None:
    """Interactive B+ Tree menu; invalid input never raises."""
    options = [
        "Insert",
        "Search",
        "Leaf Traversal",
        "Display Tree",
        "Quick Demo",
        "Exit",
    ]
    try:
        # Ask for tree order once before starting the menu loop
        order = _ask_order(default=4)
        tree = BPlusTree(order)
        print(f"  Initialized B+ Tree with order={order}.")
        # Dispatch menu actions until Exit or EOF/Ctrl+C
        while True:
            print("\n------ B+ TREE MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                keys = _ask_keys("Key(s) to insert: ")
                for key in keys or []:
                    status = "inserted" if tree.insert(key) else "duplicate, ignored"
                    print(f"  {key}: {status}")
            elif choice == "2":
                keys = _ask_keys("Key(s) to search: ")
                for key in keys or []:
                    print(f"  {key}: {'found' if tree.search(key) else 'not found'}")
            elif choice == "3":
                chain = " -> ".join(str(leaf) for leaf in tree.leaf_traversal())
                print(f"  Leaves   : {chain} -> None")
                print(f"  All keys : {tree.all_keys()}")
            elif choice == "4":
                _display(tree)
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
    # Parse CLI flag so --demo runs non-interactively
    parser = argparse.ArgumentParser(description="Practical 4(b): B+ Tree")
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
