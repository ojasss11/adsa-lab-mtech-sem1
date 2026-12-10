"""Practical 3(b): Red-Black Tree.

Aim:
    Implement a Red-Black Tree (self-balancing BST) maintaining the five
    Red-Black invariants via rotations and recoloring during insertion and
    deletion, supporting search, minimum/maximum, height, black-height,
    rotation/recolor counts, and inorder, preorder and postorder traversals.
    Duplicate keys are rejected.

Complexity (n = number of nodes, h <= 2 * log2(n + 1)):
    insert / delete / search : O(log n) worst-case time (<= 2 / <= 3 rotations)
    min / max                : O(log n) worst-case time
    traversals               : O(n) time
    space                    : O(n) for nodes (key, color, 3 pointers), O(log n) stack

Usage:
    python 3b_red_black_tree.py           # self-check, then interactive menu
    python 3b_red_black_tree.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import Any, List, Optional

RED = "RED"
BLACK = "BLACK"


class RBNode:
    __slots__ = ("key", "color", "left", "right", "parent")

    def __init__(self, key: Any, color: str = RED) -> None:
        self.key = key
        self.color: str = color
        self.left: Optional["RBNode"] = None
        self.right: Optional["RBNode"] = None
        self.parent: Optional["RBNode"] = None


class RedBlackTree:
    """Self-balancing Red-Black BST using a shared BLACK NIL sentinel."""

    def __init__(self) -> None:
        self.NIL: RBNode = RBNode(key=None, color=BLACK)
        self.NIL.left = self.NIL
        self.NIL.right = self.NIL
        self.NIL.parent = self.NIL

        self.root: RBNode = self.NIL
        self._size: int = 0
        self.rotation_count: int = 0
        self.recolor_count: int = 0
        self.last_events: List[str] = []

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.root is self.NIL

    def search(self, key: Any) -> bool:
        node = self.root
        while node is not self.NIL:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def minimum(self) -> Any:
        if self.root is self.NIL:
            raise ValueError("minimum() of empty tree")
        return self._min_node(self.root).key

    def maximum(self) -> Any:
        if self.root is self.NIL:
            raise ValueError("maximum() of empty tree")
        node = self.root
        while node.right is not self.NIL:
            node = node.right
        return node.key

    def height(self) -> int:
        """Number of levels: 0 for an empty tree, 1 for a single node."""
        return self._height(self.root)

    def black_height(self) -> int:
        """Number of BLACK non-NIL nodes on any root-to-NIL path (0 if empty)."""
        count = 0
        node = self.root
        while node is not self.NIL:
            if node.color == BLACK:
                count += 1
            node = node.left
        return count

    # ---------------- updates ----------------
    def insert(self, key: Any) -> bool:
        """Inserts key and repairs RB invariants; False if duplicate."""
        self.last_events = []
        parent = self.NIL
        current = self.root
        while current is not self.NIL:
            parent = current
            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                return False

        node = RBNode(key, color=RED)
        node.left = self.NIL
        node.right = self.NIL
        node.parent = parent

        if parent is self.NIL:
            self.root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node

        self._size += 1
        self._insert_fixup(node)
        return True

    def delete(self, key: Any) -> bool:
        """Deletes key and repairs RB invariants; False if not present."""
        self.last_events = []
        z = self.root
        while z is not self.NIL:
            if key == z.key:
                break
            z = z.left if key < z.key else z.right
        if z is self.NIL:
            return False

        y = z
        y_original_color = y.color

        if z.left is self.NIL:
            x = z.right
            self._transplant(z, z.right)
        elif z.right is self.NIL:
            x = z.left
            self._transplant(z, z.left)
        else:
            y = self._min_node(z.right)
            y_original_color = y.color
            x = y.right
            if y.parent is z:
                x.parent = y
            else:
                self._transplant(y, y.right)
                y.right = z.right
                y.right.parent = y
            self._transplant(z, y)
            y.left = z.left
            y.left.parent = y
            y.color = z.color

        self._size -= 1
        if y_original_color == BLACK:
            self._delete_fixup(x)
        self.NIL.parent = self.NIL
        return True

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

    def inorder_colored(self) -> List[str]:
        out: List[str] = []

        def walk(node: RBNode) -> None:
            if node is not self.NIL:
                walk(node.left)
                out.append(f"{node.key}({node.color[0]})")
                walk(node.right)

        walk(self.root)
        return out

    def render(self) -> List[str]:
        """Sideways drawing: root on the left, right subtree above, left below."""
        lines: List[str] = []

        def walk(node: RBNode, depth: int) -> None:
            if node is not self.NIL:
                walk(node.right, depth + 1)
                tag = "R" if node.color == RED else "B"
                lines.append("    " * depth + f"{node.key} ({tag})")
                walk(node.left, depth + 1)

        walk(self.root, 0)
        return lines

    # ---------------- rotations & fixup ----------------
    def _recolor(self, node: RBNode, color: str) -> None:
        if node is not self.NIL and node.color != color:
            node.color = color
            self.recolor_count += 1

    def _left_rotate(self, x: RBNode) -> None:
        y = x.right
        assert y is not self.NIL
        x.right = y.left
        if y.left is not self.NIL:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is self.NIL:
            self.root = y
        elif x is x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y
        self.rotation_count += 1

    def _right_rotate(self, y: RBNode) -> None:
        x = y.left
        assert x is not self.NIL
        y.left = x.right
        if x.right is not self.NIL:
            x.right.parent = y
        x.parent = y.parent
        if y.parent is self.NIL:
            self.root = x
        elif y is y.parent.left:
            y.parent.left = x
        else:
            y.parent.right = x
        x.right = y
        y.parent = x
        self.rotation_count += 1

    def _transplant(self, u: RBNode, v: RBNode) -> None:
        if u.parent is self.NIL:
            self.root = v
        elif u is u.parent.left:
            u.parent.left = v
        else:
            u.parent.right = v
        v.parent = u.parent

    def _insert_fixup(self, z: RBNode) -> None:
        while z.parent.color == RED:
            parent = z.parent
            grandparent = parent.parent
            if parent is grandparent.left:
                uncle = grandparent.right
                if uncle.color == RED:
                    self._recolor(parent, BLACK)
                    self._recolor(uncle, BLACK)
                    self._recolor(grandparent, RED)
                    self.last_events.append(f"Case 1 recolor at {grandparent.key}")
                    z = grandparent
                else:
                    if z is parent.right:
                        self.last_events.append(f"Case 2 LR left-rotate at {parent.key}")
                        z = parent
                        self._left_rotate(z)
                        parent = z.parent
                        grandparent = parent.parent
                    self._recolor(parent, BLACK)
                    self._recolor(grandparent, RED)
                    self.last_events.append(
                        f"Case 3 LL right-rotate at {grandparent.key}"
                    )
                    self._right_rotate(grandparent)
            else:
                uncle = grandparent.left
                if uncle.color == RED:
                    self._recolor(parent, BLACK)
                    self._recolor(uncle, BLACK)
                    self._recolor(grandparent, RED)
                    self.last_events.append(f"Case 1 recolor at {grandparent.key}")
                    z = grandparent
                else:
                    if z is parent.left:
                        self.last_events.append(f"Case 2 RL right-rotate at {parent.key}")
                        z = parent
                        self._right_rotate(z)
                        parent = z.parent
                        grandparent = parent.parent
                    self._recolor(parent, BLACK)
                    self._recolor(grandparent, RED)
                    self.last_events.append(
                        f"Case 3 RR left-rotate at {grandparent.key}"
                    )
                    self._left_rotate(grandparent)

        self._recolor(self.root, BLACK)

    def _delete_fixup(self, x: RBNode) -> None:
        while x is not self.root and x.color == BLACK:
            if x is x.parent.left:
                w = x.parent.right
                if w.color == RED:
                    self._recolor(w, BLACK)
                    self._recolor(x.parent, RED)
                    self._left_rotate(x.parent)
                    self.last_events.append(f"Delete Case 1 left-rotate at {x.parent.key}")
                    w = x.parent.right
                if w.left.color == BLACK and w.right.color == BLACK:
                    self._recolor(w, RED)
                    self.last_events.append(f"Delete Case 2 recolor sibling {w.key}")
                    x = x.parent
                else:
                    if w.right.color == BLACK:
                        self._recolor(w.left, BLACK)
                        self._recolor(w, RED)
                        self._right_rotate(w)
                        self.last_events.append(f"Delete Case 3 right-rotate at {w.key}")
                        w = x.parent.right
                    self._recolor(w, x.parent.color)
                    self._recolor(x.parent, BLACK)
                    self._recolor(w.right, BLACK)
                    self._left_rotate(x.parent)
                    self.last_events.append(f"Delete Case 4 left-rotate at {x.parent.key}")
                    x = self.root
            else:
                w = x.parent.left
                if w.color == RED:
                    self._recolor(w, BLACK)
                    self._recolor(x.parent, RED)
                    self._right_rotate(x.parent)
                    self.last_events.append(f"Delete Case 1 right-rotate at {x.parent.key}")
                    w = x.parent.left
                if w.right.color == BLACK and w.left.color == BLACK:
                    self._recolor(w, RED)
                    self.last_events.append(f"Delete Case 2 recolor sibling {w.key}")
                    x = x.parent
                else:
                    if w.left.color == BLACK:
                        self._recolor(w.right, BLACK)
                        self._recolor(w, RED)
                        self._left_rotate(w)
                        self.last_events.append(f"Delete Case 3 left-rotate at {w.key}")
                        w = x.parent.left
                    self._recolor(w, x.parent.color)
                    self._recolor(x.parent, BLACK)
                    self._recolor(w.left, BLACK)
                    self._right_rotate(x.parent)
                    self.last_events.append(f"Delete Case 4 right-rotate at {x.parent.key}")
                    x = self.root

        self._recolor(x, BLACK)

    # ---------------- internal helpers ----------------
    def _min_node(self, node: RBNode) -> RBNode:
        while node.left is not self.NIL:
            node = node.left
        return node

    def _height(self, node: RBNode) -> int:
        if node is self.NIL:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def _inorder(self, node: RBNode, out: List[Any]) -> None:
        if node is not self.NIL:
            self._inorder(node.left, out)
            out.append(node.key)
            self._inorder(node.right, out)

    def _preorder(self, node: RBNode, out: List[Any]) -> None:
        if node is not self.NIL:
            out.append(node.key)
            self._preorder(node.left, out)
            self._preorder(node.right, out)

    def _postorder(self, node: RBNode, out: List[Any]) -> None:
        if node is not self.NIL:
            self._postorder(node.left, out)
            self._postorder(node.right, out)
            out.append(node.key)


def build(values) -> RedBlackTree:
    tree = RedBlackTree()
    for v in values:
        tree.insert(v)
    return tree


def demo() -> None:
    """Deterministic walkthrough of RB fixups, traversals, and deletions."""
    print("=" * 55)
    print("  PRACTICAL 3(b): RED-BLACK TREE")
    print("=" * 55)

    values = [10, 20, 30, 40, 50, 25]
    tree = RedBlackTree()
    print("Inserting sequence:", values)
    for key in values:
        tree.insert(key)
        if tree.last_events:
            print(f"  insert({key}) -> {', '.join(tree.last_events)}")
        else:
            print(f"  insert({key}) -> root / no violation")

    print("\nTree (sideways, right on top, left below):")
    for line in tree.render():
        print("  " + line)

    print("\nInorder (colored) :", " ".join(tree.inorder_colored()))
    print("Inorder           :", tree.inorder())
    print("Preorder          :", tree.preorder())
    print("Postorder         :", tree.postorder())
    print(
        f"Size={len(tree)}  Height={tree.height()}  BlackHeight={tree.black_height()}  "
        f"Min={tree.minimum()}  Max={tree.maximum()}  "
        f"Rotations={tree.rotation_count}  Recolors={tree.recolor_count}"
    )

    print("\ninsert(20) duplicate ->", tree.insert(20))
    print("search(25)           ->", tree.search(25))
    print("search(99)           ->", tree.search(99))

    print("\nDeletion walkthrough:")
    for key in (10, 20, 99):
        ok = tree.delete(key)
        events = f" [{', '.join(tree.last_events)}]" if tree.last_events else ""
        print(f"  delete({key}) -> {ok}{events} | inorder: {' '.join(tree.inorder_colored())}")


def _verify_rb(tree: RedBlackTree) -> int:
    """Verifies all 5 Red-Black invariants, BST ordering, parent links, and size."""
    assert tree.NIL.color == BLACK, "NIL sentinel must stay BLACK"

    keys = tree.inorder()
    assert keys == sorted(keys)
    assert len(keys) == len(set(keys)) == len(tree)

    if tree.root is tree.NIL:
        assert len(tree) == 0
        return 0

    assert tree.root.color == BLACK, f"Root {tree.root.key} must be BLACK"
    assert tree.root.parent is tree.NIL, "Root parent must be NIL"

    visited = 0

    def check(node: RBNode) -> int:
        nonlocal visited
        if node is tree.NIL:
            return 0
        visited += 1
        assert node.color in (RED, BLACK)

        if node.left is not tree.NIL:
            assert node.left.parent is node
            assert node.left.key < node.key
        if node.right is not tree.NIL:
            assert node.right.parent is node
            assert node.right.key > node.key

        if node.color == RED:
            assert node.left.color == BLACK, (
                f"Red-Red violation: {node.key}(R) -> left {node.left.key}(R)"
            )
            assert node.right.color == BLACK, (
                f"Red-Red violation: {node.key}(R) -> right {node.right.key}(R)"
            )

        left_bh = check(node.left)
        right_bh = check(node.right)
        assert left_bh == right_bh, (
            f"Black-height mismatch at {node.key}: left={left_bh}, right={right_bh}"
        )
        return left_bh + (1 if node.color == BLACK else 0)

    bh = check(tree.root)
    assert visited == len(tree)
    assert bh == tree.black_height()
    return bh


def self_check() -> None:
    """Assert-based tests for empty tree, RB invariants, all fixups, and fuzz."""
    # Empty tree
    empty = RedBlackTree()
    assert empty.is_empty() and len(empty) == 0
    assert empty.height() == 0 and empty.black_height() == 0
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
    assert _verify_rb(empty) == 0

    # Single node is BLACK
    one = build([42])
    assert one.root.color == BLACK and one.black_height() == 1
    assert _verify_rb(one) == 1

    # Case 2 + Case 3 (LR and RL)
    lr = build([30, 10, 20])
    assert lr.root.key == 20 and lr.root.color == BLACK
    assert _verify_rb(lr) == 1

    rl = build([10, 30, 20])
    assert rl.root.key == 20 and rl.root.color == BLACK
    assert _verify_rb(rl) == 1

    # Canonical sequence
    t = build([10, 20, 30, 40, 50, 25])
    assert t.root.key == 20 and t.root.color == BLACK
    assert t.black_height() == 2 and t.rotation_count == 2
    assert t.inorder() == [10, 20, 25, 30, 40, 50]
    assert t.preorder() == [20, 10, 40, 30, 25, 50]
    assert t.postorder() == [10, 25, 30, 50, 40, 20]
    assert (t.minimum(), t.maximum()) == (10, 50)
    assert _verify_rb(t) == 2

    # Duplicates rejected without changing size or rotations
    assert t.insert(20) is False and t.insert(25) is False
    assert len(t) == 6 and t.rotation_count == 2

    # Sequential insertion 1..100 stays within 2 * log2(n + 1) height bound
    seq = build(range(1, 101))
    assert len(seq) == 100 and seq.height() <= 13
    _verify_rb(seq)

    # Deletion tests (RED leaf, BLACK leaf, root, missing, full teardown)
    t = build([10, 20, 30, 40, 50, 25])
    assert t.delete(25) is True
    _verify_rb(t)
    assert t.delete(10) is True
    _verify_rb(t)
    assert t.delete(20) is True
    _verify_rb(t)
    assert t.delete(999) is False
    for k in list(t.inorder()):
        assert t.delete(k) is True and not t.search(k)
        _verify_rb(t)
    assert t.is_empty() and len(t) == 0

    # Randomised seeded insert/delete fuzz test against reference set
    rng = random.Random(42)
    fuzz, reference = RedBlackTree(), set()
    for _ in range(2000):
        key = rng.randint(0, 80)
        if rng.random() < 0.55:
            assert fuzz.insert(key) == (key not in reference)
            reference.add(key)
        else:
            assert fuzz.delete(key) == (key in reference)
            reference.discard(key)
        assert fuzz.inorder() == sorted(reference)
        _verify_rb(fuzz)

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


def _display(tree: RedBlackTree) -> None:
    if tree.is_empty():
        print("  Tree is empty")
        return
    print(
        f"  Size={len(tree)}  Height={tree.height()}  BlackHeight={tree.black_height()}  "
        f"Min={tree.minimum()}  Max={tree.maximum()}  "
        f"Rotations={tree.rotation_count}  Recolors={tree.recolor_count}"
    )
    print("  Tree (rotated 90 degrees: root on the left, right subtree on top):")
    for line in tree.render():
        print("    " + line)


def menu() -> None:
    """Interactive Red-Black tree menu; invalid input never raises."""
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
    tree = RedBlackTree()
    try:
        while True:
            print("\n------ RED-BLACK TREE MENU ------")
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
                print("  Colored  :", " ".join(tree.inorder_colored()))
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
    parser = argparse.ArgumentParser(description="Practical 3(b): Red-Black Tree")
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
