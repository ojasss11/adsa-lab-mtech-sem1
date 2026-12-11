"""Practical 4(a): B-Tree.

Aim:
    Implement a B-Tree of minimum degree t (t >= 2) supporting pre-emptive
    child splitting on insertion, key search, inorder traversal, and indented
    tree structure display. Duplicate keys are retained in sorted order.

Complexity (n = number of keys, t = minimum degree >= 2, h <= log_t((n + 1) / 2)):
    search / insert : O(t * log_t n) = O(log n) for fixed t
    inorder         : O(n) time
    space           : O(n) for nodes, O(log_t n) recursion stack

Usage:
    python 4a_b_tree.py           # self-check, then interactive menu
    python 4a_b_tree.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import Any, List, Optional


class BTreeNode:
    # Compact node layout: leaf flag, sorted keys, and child pointers
    __slots__ = ("leaf", "keys", "children")

    def __init__(self, leaf: bool = False) -> None:
        self.leaf: bool = leaf
        self.keys: List[Any] = []
        self.children: List["BTreeNode"] = []


class BTree:
    """Balanced multi-way search tree of minimum degree t (t >= 2)."""

    def __init__(self, t: int = 2) -> None:
        # Minimum degree t >= 2 guarantees every non-root node has [t-1, 2t-1] keys
        if t < 2:
            raise ValueError("Minimum degree t must be at least 2")
        # Start with an empty leaf node as the root
        self.root: BTreeNode = BTreeNode(True)
        self.t: int = t

    # ---------------- queries ----------------
    def search(self, key: Any, node: Optional[BTreeNode] = None) -> Optional[BTreeNode]:
        """Returns the BTreeNode containing key, or None if not found."""
        if node is None:
            node = self.root

        # Advance past keys smaller than the target to find key or child branch
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        # Exact match at index i in current node
        if i < len(node.keys) and key == node.keys[i]:
            return node

        # Leaf reached without match: key is absent
        if node.leaf:
            return None

        # Descend into the child bracketed by node.keys[i - 1] and node.keys[i]
        return self.search(key, node.children[i])

    def height(self) -> int:
        """Number of levels: 1 for a single root node (even when empty)."""
        levels = 1
        node = self.root
        # All leaves lie at equal depth in a B-Tree, so following children[0] suffices
        while not node.leaf:
            levels += 1
            node = node.children[0]
        return levels

    # ---------------- updates ----------------
    def split_child(self, parent: BTreeNode, i: int) -> None:
        """Splits full child parent.children[i] (2t - 1 keys) around median."""
        t = self.t
        old_child = parent.children[i]
        new_child = BTreeNode(old_child.leaf)

        # Promote median key at index t-1; distribute remaining 2t-2 keys evenly
        middle_key = old_child.keys[t - 1]
        new_child.keys = old_child.keys[t:]
        old_child.keys = old_child.keys[: t - 1]

        # Internal nodes must also split their 2t children across old and new halves
        if not old_child.leaf:
            new_child.children = old_child.children[t:]
            old_child.children = old_child.children[:t]

        # Link new right sibling and insert promoted median key into parent
        parent.children.insert(i + 1, new_child)
        parent.keys.insert(i, middle_key)

    def insert(self, key: Any) -> None:
        """Inserts key using pre-emptive top-down splitting (duplicates kept)."""
        root = self.root
        # Full root (2t - 1 keys) triggers height growth via a new root above it
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(False)
            self.root = new_root
            new_root.children.append(root)
            self.split_child(new_root, 0)
            self.insert_non_full(new_root, key)
        else:
            self.insert_non_full(root, key)

    def insert_non_full(self, node: BTreeNode, key: Any) -> None:
        i = len(node.keys) - 1
        if node.leaf:
            # Shift larger keys right to insert key in sorted position inside leaf
            node.keys.append(key)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = key
        else:
            # Find child index i where key belongs
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            # Pre-emptively split full child before descending so recursion never backtracks
            if len(node.children[i].keys) == 2 * self.t - 1:
                self.split_child(node, i)
                # After split, key may belong to the newly promoted right half
                if key > node.keys[i]:
                    i += 1
            self.insert_non_full(node.children[i], key)

    # ---------------- traversals & display ----------------
    def inorder(self, node: Optional[BTreeNode] = None) -> List[Any]:
        """Returns all keys in sorted order."""
        if node is None:
            node = self.root

        result: List[Any] = []
        # Interleave each left child subtree with its separating parent key
        for i, key in enumerate(node.keys):
            if not node.leaf:
                result.extend(self.inorder(node.children[i]))
            result.append(key)
        # Visit the rightmost child subtree after the last key
        if not node.leaf:
            result.extend(self.inorder(node.children[-1]))
        return result

    def render(self, node: Optional[BTreeNode] = None, level: int = 0) -> List[str]:
        """Returns indented lines representing the B-Tree hierarchy."""
        if node is None:
            node = self.root
        lines = ["    " * level + str(node.keys)]
        if not node.leaf:
            for child in node.children:
                lines.extend(self.render(child, level + 1))
        return lines

    def display_tree(self, node: Optional[BTreeNode] = None, level: int = 0) -> None:
        for line in self.render(node, level):
            print(line)


def build(t: int, values) -> BTree:
    tree = BTree(t)
    for v in values:
        tree.insert(v)
    return tree


def _structure(node: BTreeNode) -> list:
    """Nested-list snapshot of the tree: [keys, [child snapshots]]."""
    if node.leaf:
        return [node.keys]
    return [node.keys, [_structure(c) for c in node.children]]


def _is_valid_btree(tree: BTree) -> bool:
    """Checks key-count limits, sorted keys, bounds, child counts, and leaf depth."""
    t = tree.t
    leaf_depths = set()

    def walk(node: BTreeNode, depth: int, is_root: bool, low: Any, high: Any) -> bool:
        # Enforce B-Tree key-count bounds, sortedness, and value-range invariants
        if len(node.keys) > 2 * t - 1:
            return False
        if not is_root and len(node.keys) < t - 1:
            return False
        if node.keys != sorted(node.keys):
            return False
        if any((low is not None and k < low) or (high is not None and k > high) for k in node.keys):
            return False
        if node.leaf:
            leaf_depths.add(depth)
            return True
        if is_root and len(node.keys) < 1:
            return False
        if len(node.children) != len(node.keys) + 1:
            return False
        # Partition [low, high] into child intervals using node.keys as separators
        bounds = [low] + node.keys + [high]
        return all(
            walk(c, depth + 1, False, bounds[i], bounds[i + 1])
            for i, c in enumerate(node.children)
        )

    # All leaves must share the exact same depth
    return walk(tree.root, 0, True, None, None) and len(leaf_depths) == 1


def demo() -> None:
    """Deterministic walkthrough of B-Tree insertion, display, inorder, and search."""
    print("=" * 55)
    print("  PRACTICAL 4(a): B-TREE (t=2)")
    print("=" * 55)

    values = [10, 20, 5, 6, 12, 30, 7, 17]
    btree = build(2, values)
    print("Inserted values :", values)
    print("\nB-Tree Structure:")
    btree.display_tree()

    print("\nInorder Traversal:", btree.inorder())
    for key in (12, 15):
        status = "found" if btree.search(key) is not None else "not found"
        print(f"search({key}) -> {status}")


def self_check() -> None:
    """Assert-based invariant checks matching and extending audited notebook tests."""
    # Test 1: empty tree (t=2)
    empty = BTree(2)
    assert empty.inorder() == []
    assert empty.search(5) is None
    assert _is_valid_btree(empty)

    # Test 2: canonical sample values (t=2)
    sample = build(2, [10, 20, 5, 6, 12, 30, 7, 17])
    assert _structure(sample.root) == [[10, 20], [[[5, 6, 7]], [[12, 17]], [[30]]]]
    assert sample.inorder() == [5, 6, 7, 10, 12, 17, 20, 30]
    assert [sample.search(k) is not None for k in (5, 17, 30)] == [True, True, True]
    assert [sample.search(k) is not None for k in (1, 15, 99)] == [False, False, False]
    assert _is_valid_btree(sample)

    # Test 3: ascending inserts 1..20 (t=3) force repeated root splits
    ascending = build(3, list(range(1, 21)))
    assert ascending.inorder() == list(range(1, 21))
    assert _structure(ascending.root) == [
        [9],
        [
            [[3, 6], [[[1, 2]], [[4, 5]], [[7, 8]]]],
            [[12, 15], [[[10, 11]], [[13, 14]], [[16, 17, 18, 19, 20]]]],
        ],
    ]
    assert _is_valid_btree(ascending)

    # Test 4: descending inserts 15..1 (t=2)
    descending = build(2, list(range(15, 0, -1)))
    assert descending.inorder() == list(range(1, 16))
    assert _is_valid_btree(descending)

    # Test 5: duplicate keys are retained
    dups = build(2, [5, 3, 5, 1, 5, 3])
    assert dups.inorder() == [1, 3, 3, 5, 5, 5]
    assert _is_valid_btree(dups)

    # Test 6: invalid minimum degree t=1 raises ValueError
    try:
        BTree(1)
        raise AssertionError("BTree(1) must raise ValueError")
    except ValueError:
        pass

    # Test 7: seeded randomized insert fuzz tests for t=2 and t=3
    rng = random.Random(42)
    for degree in (2, 3):
        fuzz = BTree(degree)
        inserted: List[int] = []
        for _ in range(250):
            key = rng.randint(0, 120)
            fuzz.insert(key)
            inserted.append(key)
            assert _is_valid_btree(fuzz)
        assert fuzz.inorder() == sorted(inserted)
        assert all(fuzz.search(k) is not None for k in set(inserted))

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


def _ask_degree(default: int = 2) -> int:
    while True:
        raw = _ask(f"Enter minimum degree t (default {default}): ")
        if raw == "":
            return default
        try:
            t = int(raw)
            if t >= 2:
                return t
        except ValueError:
            pass
        print("  Invalid degree. Enter an integer >= 2 (or press Enter for 2).")


def _display(tree: BTree) -> None:
    keys = tree.inorder()
    print(f"  Degree t={tree.t}  Keys={len(keys)}  Height={tree.height()}")
    if not keys:
        print("  Tree is empty: []")
        return
    print("  B-Tree Structure:")
    for line in tree.render():
        print("    " + line)


def menu() -> None:
    """Interactive B-Tree menu; invalid input never raises."""
    options = [
        "Insert",
        "Search",
        "Inorder Traversal",
        "Display Tree",
        "Quick Demo",
        "Exit",
    ]
    try:
        # Prompt for minimum degree once before entering the command loop
        t = _ask_degree(default=2)
        tree = BTree(t)
        print(f"  Initialized B-Tree with minimum degree t={t}.")
        # Dispatch menu actions until Exit or EOF/Ctrl+C
        while True:
            print("\n------ B-TREE MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                keys = _ask_keys("Key(s) to insert: ")
                for key in keys or []:
                    tree.insert(key)
                    print(f"  {key}: inserted")
            elif choice == "2":
                keys = _ask_keys("Key(s) to search: ")
                for key in keys or []:
                    found = tree.search(key) is not None
                    print(f"  {key}: {'found' if found else 'not found'}")
            elif choice == "3":
                print("  Inorder :", tree.inorder())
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
    parser = argparse.ArgumentParser(description="Practical 4(a): B-Tree")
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
