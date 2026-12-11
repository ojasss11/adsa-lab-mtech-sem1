"""Practical 3(a): AVL Tree.

Aim:
    Implement an AVL (Adelson-Velsky and Landis) self-balancing Binary Search
    Tree supporting insertion, deletion, search, minimum/maximum, height,
    balance-factor tracking, rotation counting, and inorder, preorder and
    postorder traversals. Duplicate keys are rejected.

Complexity (n = number of nodes, h = height <= 1.44 * log2(n + 2)):
    insert / delete / search : O(log n) worst-case time
    min / max                : O(log n) worst-case time
    traversals               : O(n) time
    space                    : O(n) for nodes, O(log n) recursion stack

Usage:
    python 3a_avl_tree.py           # self-check, then interactive menu
    python 3a_avl_tree.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import Any, List, Optional


class AVLNode:
    # __slots__ omits __dict__ to reduce per-node memory overhead; leaf height starts at 1.
    __slots__ = ("key", "left", "right", "height")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.left: Optional["AVLNode"] = None
        self.right: Optional["AVLNode"] = None
        self.height: int = 1


class AVLTree:
    """Height-balanced BST with unique keys: |bf(v)| <= 1 at every node."""

    def __init__(self) -> None:
        # Track tree root, cached node count, cumulative rotations, and last-op log.
        self.root: Optional[AVLNode] = None
        self._size: int = 0
        self.rotation_count: int = 0
        self.last_events: List[str] = []

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.root is None

    def search(self, key: Any) -> bool:
        # Standard iterative BST search: O(log n) worst-case due to AVL height bound.
        node = self.root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def minimum(self) -> Any:
        if self.root is None:
            raise ValueError("minimum() of empty tree")
        return self._min_node(self.root).key

    def maximum(self) -> Any:
        if self.root is None:
            raise ValueError("maximum() of empty tree")
        # Maximum key lies at the rightmost node of the BST.
        node = self.root
        while node.right is not None:
            node = node.right
        return node.key

    def height(self) -> int:
        """Number of levels: 0 for an empty tree, 1 for a single node."""
        return self._node_height(self.root)

    def balance_factor(self, node: Optional[AVLNode]) -> int:
        """Returns height(left) - height(right); 0 for None."""
        if node is None:
            return 0
        return self._node_height(node.left) - self._node_height(node.right)

    # ---------------- updates ----------------
    def insert(self, key: Any) -> bool:
        """Inserts key and rebalances; returns False if it is a duplicate."""
        # Reset per-operation event log and track via mutable flag whether a new key was added.
        self.last_events = []
        inserted = [False]
        self.root = self._insert(self.root, key, inserted)
        if inserted[0]:
            self._size += 1
        return inserted[0]

    def delete(self, key: Any) -> bool:
        """Deletes key and rebalances; returns False if it is not present."""
        # Reset per-operation event log and decrement size only when key was present.
        self.last_events = []
        deleted = [False]
        self.root = self._delete(self.root, key, deleted)
        if deleted[0]:
            self._size -= 1
        return deleted[0]

    # ---------------- traversals & display ----------------
    def inorder(self) -> List[Any]:
        out: List[Any] = []
        self._inorder(self.root, out)
        return out

    def preorder(self) -> List[Any]:
        out: List[Any] = []
        self._preorder(self.root, out)
        return out

    def postorder(self) -> List[Any]:
        out: List[Any] = []
        self._postorder(self.root, out)
        return out

    def render(self) -> List[str]:
        """Sideways drawing: root on the left, right subtree above, left below."""
        lines: List[str] = []

        def walk(node: Optional[AVLNode], depth: int) -> None:
            if node is not None:
                walk(node.right, depth + 1)
                bf = self.balance_factor(node)
                bf_str = f"{bf:+d}" if bf != 0 else "0"
                lines.append("    " * depth + f"{node.key} (bf={bf_str})")
                walk(node.left, depth + 1)

        walk(self.root, 0)
        return lines

    # ---------------- rotations & rebalancing ----------------
    @staticmethod
    def _node_height(node: Optional[AVLNode]) -> int:
        return 0 if node is None else node.height

    def _update_height(self, node: AVLNode) -> None:
        node.height = 1 + max(
            self._node_height(node.left),
            self._node_height(node.right),
        )

    def _rotate_right(self, y: AVLNode) -> AVLNode:
        """Single right rotation (LL repair)."""
        # Promote left child x as new root; relocate x.right (t2) as y.left.
        x = y.left
        assert x is not None
        t2 = x.right

        x.right = y
        y.left = t2

        # Recompute heights bottom-up (child y first, then new parent x).
        self._update_height(y)
        self._update_height(x)
        self.rotation_count += 1
        return x

    def _rotate_left(self, x: AVLNode) -> AVLNode:
        """Single left rotation (RR repair)."""
        # Promote right child y as new root; relocate y.left (t2) as x.right.
        y = x.right
        assert y is not None
        t2 = y.left

        y.left = x
        x.right = t2

        # Recompute heights bottom-up (child x first, then new parent y).
        self._update_height(x)
        self._update_height(y)
        self.rotation_count += 1
        return y

    def _rebalance(self, node: AVLNode) -> AVLNode:
        """Updates height and restores |bf| <= 1 via LL, LR, RR, or RL rotations."""
        # Recompute ancestor height before computing balance factor bf = h(left) - h(right).
        self._update_height(node)
        bf = self.balance_factor(node)

        # Left-heavy subtree (bf > 1): distinguish LL (bf(left) >= 0) vs LR (bf(left) < 0).
        if bf > 1:
            assert node.left is not None
            # LL case: single right rotation at node.
            if self.balance_factor(node.left) >= 0:
                self.last_events.append(f"LL Rotation (right at {node.key})")
                return self._rotate_right(node)
            # LR case: left-rotate left child first, then right-rotate node.
            self.last_events.append(
                f"LR Rotation (left at {node.left.key}, right at {node.key})"
            )
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        # Right-heavy subtree (bf < -1): distinguish RR (bf(right) <= 0) vs RL (bf(right) > 0).
        if bf < -1:
            assert node.right is not None
            # RR case: single left rotation at node.
            if self.balance_factor(node.right) <= 0:
                self.last_events.append(f"RR Rotation (left at {node.key})")
                return self._rotate_left(node)
            # RL case: right-rotate right child first, then left-rotate node.
            self.last_events.append(
                f"RL Rotation (right at {node.right.key}, left at {node.key})"
            )
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        # Subtree satisfies |bf| <= 1; no rotation needed.
        return node

    # ---------------- recursive helpers ----------------
    def _insert(self, node: Optional[AVLNode], key: Any, inserted: list) -> AVLNode:
        # Base case: empty slot found -> allocate new leaf node.
        if node is None:
            inserted[0] = True
            return AVLNode(key)
        # Recurse left/right; ignore duplicate keys without triggering rebalance.
        if key < node.key:
            node.left = self._insert(node.left, key, inserted)
        elif key > node.key:
            node.right = self._insert(node.right, key, inserted)
        else:
            return node
        # Rebalance on the way back up the recursion stack.
        return self._rebalance(node)

    def _delete(self, node: Optional[AVLNode], key: Any, deleted: list) -> Optional[AVLNode]:
        # Key not found in subtree.
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete(node.left, key, deleted)
        elif key > node.key:
            node.right = self._delete(node.right, key, deleted)
        else:
            deleted[0] = True
            # Case 1 / 2: 0 or 1 child -> splice non-None child directly.
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # Case 3: 2 children -> replace with inorder successor and delete successor from right subtree.
            successor = self._min_node(node.right)
            node.key = successor.key
            node.right = self._delete(node.right, successor.key, [False])
        # Rebalance every ancestor along the deletion path.
        return self._rebalance(node)

    @staticmethod
    def _min_node(node: AVLNode) -> AVLNode:
        while node.left is not None:
            node = node.left
        return node

    def _inorder(self, node: Optional[AVLNode], out: List[Any]) -> None:
        if node is not None:
            self._inorder(node.left, out)
            out.append(node.key)
            self._inorder(node.right, out)

    def _preorder(self, node: Optional[AVLNode], out: List[Any]) -> None:
        if node is not None:
            out.append(node.key)
            self._preorder(node.left, out)
            self._preorder(node.right, out)

    def _postorder(self, node: Optional[AVLNode], out: List[Any]) -> None:
        if node is not None:
            self._postorder(node.left, out)
            self._postorder(node.right, out)
            out.append(node.key)


def build(values) -> AVLTree:
    tree = AVLTree()
    for v in values:
        tree.insert(v)
    return tree


def demo() -> None:
    """Deterministic walkthrough of AVL rotations, traversals, and deletions."""
    print("=" * 55)
    print("  PRACTICAL 3(a): AVL TREE")
    print("=" * 55)

    values = [10, 20, 30, 40, 50, 25]
    tree = AVLTree()
    print("Inserting sequence:", values)
    for key in values:
        tree.insert(key)
        if tree.last_events:
            print(f"  insert({key}) -> {', '.join(tree.last_events)}")
        else:
            print(f"  insert({key}) -> balanced")

    print("\nTree (sideways, right on top, left below):")
    for line in tree.render():
        print("  " + line)

    print("\nInorder    :", tree.inorder())
    print("Preorder   :", tree.preorder())
    print("Postorder  :", tree.postorder())
    print(
        f"Size={len(tree)}  Height={tree.height()}  "
        f"Min={tree.minimum()}  Max={tree.maximum()}  "
        f"Total Rotations={tree.rotation_count}"
    )

    print("\ninsert(30) duplicate ->", tree.insert(30))
    print("search(25)           ->", tree.search(25))
    print("search(99)           ->", tree.search(99))

    print("\nDeletion walkthrough:")
    for key in (10, 30, 99):
        ok = tree.delete(key)
        events = f" [{', '.join(tree.last_events)}]" if tree.last_events else ""
        print(f"  delete({key}) -> {ok}{events} | inorder: {tree.inorder()}")

    # Quick showcase of LL and LR cases
    ll = AVLTree()
    for k in (30, 20, 10):
        ll.insert(k)
    print("\nLL example [30, 20, 10] ->", ll.last_events, "| preorder:", ll.preorder())

    lr = AVLTree()
    for k in (30, 10, 20):
        lr.insert(k)
    print("LR example [30, 10, 20] ->", lr.last_events, "| preorder:", lr.preorder())


def _verify_avl(tree: AVLTree) -> None:
    """Verifies BST order, stored heights, size, and |bf| <= 1 at every node."""
    # Verify inorder keys are strictly sorted and tree size matches unique count.
    keys = tree.inorder()
    assert keys == sorted(keys)
    assert len(keys) == len(set(keys)) == len(tree)

    visited = 0

    # Recursive post-order check of stored heights, |bf| <= 1, and BST ordering.
    def check(node: Optional[AVLNode]) -> int:
        nonlocal visited
        if node is None:
            return 0
        visited += 1
        lh = check(node.left)
        rh = check(node.right)
        assert node.height == 1 + max(lh, rh), f"stale height at {node.key}"
        bf = lh - rh
        assert -1 <= bf <= 1, f"AVL invariant violated at {node.key}: bf={bf}"
        if node.left is not None:
            assert node.left.key < node.key
        if node.right is not None:
            assert node.right.key > node.key
        return node.height

    h = check(tree.root)
    assert visited == len(tree)
    assert h == tree.height()


def self_check() -> None:
    """Assert-based tests for empty tree, LL/RR/LR/RL rotations, deletions, and fuzz."""
    # Empty tree
    empty = AVLTree()
    assert empty.is_empty() and len(empty) == 0 and empty.height() == 0
    assert empty.inorder() == [] and empty.preorder() == [] and empty.postorder() == []
    assert empty.search(10) is False and empty.delete(10) is False
    try:
        empty.minimum()
        raise AssertionError("minimum() on empty tree must raise")
    except ValueError:
        pass
    try:
        empty.maximum()
        raise AssertionError("maximum() on empty tree must raise")
    except ValueError:
        pass
    _verify_avl(empty)

    # All 4 rotation cases
    ll = build([30, 20, 10])
    assert ll.preorder() == [20, 10, 30] and ll.rotation_count == 1
    _verify_avl(ll)

    rr = build([10, 20, 30])
    assert rr.preorder() == [20, 10, 30] and rr.rotation_count == 1
    _verify_avl(rr)

    lr = build([30, 10, 20])
    assert lr.preorder() == [20, 10, 30] and lr.rotation_count == 2
    _verify_avl(lr)

    rl = build([10, 30, 20])
    assert rl.preorder() == [20, 10, 30] and rl.rotation_count == 2
    _verify_avl(rl)

    # Canonical sequence
    t = build([10, 20, 30, 40, 50, 25])
    assert t.root is not None and t.root.key == 30
    assert t.height() == 3 and t.rotation_count == 4
    assert t.inorder() == [10, 20, 25, 30, 40, 50]
    assert t.preorder() == [30, 20, 10, 25, 40, 50]
    assert t.postorder() == [10, 25, 20, 50, 40, 30]
    assert (t.minimum(), t.maximum()) == (10, 50)
    _verify_avl(t)

    # Duplicates rejected without changing size or rotation_count
    assert t.insert(30) is False and t.insert(25) is False
    assert len(t) == 6 and t.rotation_count == 4

    # Sorted insertion remains O(log n) tall
    seq = build(range(1, 101))
    assert seq.height() <= 8 and len(seq) == 100
    _verify_avl(seq)

    # Deletion triggering rebalancing and full teardown
    t = build([10, 20, 30, 40, 50, 25])
    assert t.delete(10) is True
    assert t.delete(30) is True
    assert t.delete(999) is False
    _verify_avl(t)
    for k in list(t.inorder()):
        assert t.delete(k) is True and not t.search(k)
        _verify_avl(t)
    assert t.is_empty() and len(t) == 0

    # Randomised seeded insert/delete fuzz test against reference set
    rng = random.Random(42)
    fuzz, reference = AVLTree(), set()
    for _ in range(2000):
        key = rng.randint(0, 80)
        if rng.random() < 0.55:
            assert fuzz.insert(key) == (key not in reference)
            reference.add(key)
        else:
            assert fuzz.delete(key) == (key in reference)
            reference.discard(key)
        assert fuzz.inorder() == sorted(reference)
        _verify_avl(fuzz)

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
        print("  Invalid input. Keys must be integers, e.g. 10 20 30")
        return None


def _display(tree: AVLTree) -> None:
    if tree.is_empty():
        print("  Tree is empty")
        return
    print(
        f"  Size={len(tree)}  Height={tree.height()}  "
        f"Min={tree.minimum()}  Max={tree.maximum()}  "
        f"Rotations={tree.rotation_count}"
    )
    print("  Tree (rotated 90 degrees: root on the left, right subtree on top):")
    for line in tree.render():
        print("    " + line)


def menu() -> None:
    """Interactive AVL tree menu; invalid input never raises."""
    options = [
        "Insert",
        "Delete",
        "Search",
        "Inorder",
        "Preorder",
        "Postorder",
        "Display",
        "Quick Demo",
        "Exit",
    ]
    tree = AVLTree()
    try:
        while True:
            print("\n------ AVL TREE MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                keys = _ask_keys("Key(s) to insert: ")
                for key in keys or []:
                    if tree.insert(key):
                        events = f" ({', '.join(tree.last_events)})" if tree.last_events else ""
                        print(f"  {key}: inserted{events}")
                    else:
                        print(f"  {key}: duplicate, ignored")
            elif choice == "2":
                keys = _ask_keys("Key(s) to delete: ")
                for key in keys or []:
                    if tree.delete(key):
                        events = f" ({', '.join(tree.last_events)})" if tree.last_events else ""
                        print(f"  {key}: deleted{events}")
                    else:
                        print(f"  {key}: not found")
            elif choice == "3":
                keys = _ask_keys("Key(s) to search: ")
                for key in keys or []:
                    print(f"  {key}: {'found' if tree.search(key) else 'not found'}")
            elif choice == "4":
                print("  Inorder  :", tree.inorder())
            elif choice == "5":
                print("  Preorder :", tree.preorder())
            elif choice == "6":
                print("  Postorder:", tree.postorder())
            elif choice == "7":
                _display(tree)
            elif choice == "8":
                demo()
            elif choice == "9":
                print("Exiting.")
                return
            else:
                print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    # Parse CLI flag: --demo runs non-interactive walkthrough + self_check; default starts menu.
    parser = argparse.ArgumentParser(description="Practical 3(a): AVL Tree")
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
