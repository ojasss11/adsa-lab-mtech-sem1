"""Practical 2(a): Binary Search Tree (BST).

Aim:
    Implement a Binary Search Tree supporting insertion, search, deletion
    (leaf, one-child and two-child cases), minimum/maximum, height, and
    inorder, preorder and postorder traversals. Duplicate keys are rejected.

Complexity (n = number of nodes, h = height of the tree):
    insert / search / delete : O(h) time -> O(log n) average, O(n) worst (skewed)
    min / max                : O(h) time
    traversals / height      : O(n) time
    space                    : O(n) for nodes, O(h) recursion stack

Usage:
    python 2a_binary_search_tree.py           # self-check, then interactive menu
    python 2a_binary_search_tree.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import Any, List, Optional


class Node:
    # __slots__ restricts instance attributes to key/left/right for lower per-node memory overhead.
    __slots__ = ("key", "left", "right")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.left: Optional["Node"] = None
        self.right: Optional["Node"] = None


class BinarySearchTree:
    """BST with unique keys: left subtree < node < right subtree."""

    def __init__(self) -> None:
        # Empty tree starts with root = None and node count = 0.
        self.root: Optional[Node] = None
        self._size = 0

    # ---------------- queries ----------------
    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.root is None

    def search(self, key: Any) -> bool:
        # Iterative BST descent: follow left for smaller keys, right for larger keys.
        node = self.root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def minimum(self) -> Any:
        # Smallest key in a BST always sits at the leftmost node.
        if self.root is None:
            raise ValueError("minimum() of empty tree")
        return self._min_node(self.root).key

    def maximum(self) -> Any:
        # Largest key in a BST always sits at the rightmost node.
        if self.root is None:
            raise ValueError("maximum() of empty tree")
        node = self.root
        while node.right is not None:
            node = node.right
        return node.key

    def height(self) -> int:
        """Number of levels: 0 for an empty tree, 1 for a single node."""
        return self._height(self.root)

    # ---------------- updates ----------------
    def insert(self, key: Any) -> bool:
        """Inserts key; returns False if it is a duplicate."""
        # Single-element list lets _insert report whether a new node was actually added.
        inserted = [False]
        self.root = self._insert(self.root, key, inserted)
        if inserted[0]:
            self._size += 1
        return inserted[0]

    def delete(self, key: Any) -> bool:
        """Deletes key; returns False if it is not present."""
        # Single-element list tracks whether key existed so _size is decremented accurately.
        deleted = [False]
        self.root = self._delete(self.root, key, deleted)
        if deleted[0]:
            self._size -= 1
        return deleted[0]

    # ---------------- traversals ----------------
    def inorder(self) -> List[Any]:
        # Left -> Root -> Right yields keys in strictly ascending order.
        out: List[Any] = []
        self._inorder(self.root, out)
        return out

    def preorder(self) -> List[Any]:
        # Root -> Left -> Right captures top-down tree structure.
        out: List[Any] = []
        self._preorder(self.root, out)
        return out

    def postorder(self) -> List[Any]:
        # Left -> Right -> Root visits children before their parent.
        out: List[Any] = []
        self._postorder(self.root, out)
        return out

    def render(self) -> List[str]:
        """Sideways drawing: root on the left, right subtree above, left below."""
        lines: List[str] = []

        # Reverse inorder (Right -> Root -> Left) prints top-to-bottom as a rotated tree.
        def walk(node: Optional[Node], depth: int) -> None:
            if node is not None:
                walk(node.right, depth + 1)
                lines.append("    " * depth + str(node.key))
                walk(node.left, depth + 1)

        walk(self.root, 0)
        return lines

    # ---------------- recursive helpers ----------------
    def _insert(self, node: Optional[Node], key: Any, inserted: list) -> Node:
        # Base case: reached an empty child slot, so allocate and return the new leaf.
        if node is None:
            inserted[0] = True
            return Node(key)
        # Recurse left or right; equal keys are ignored to reject duplicates.
        if key < node.key:
            node.left = self._insert(node.left, key, inserted)
        elif key > node.key:
            node.right = self._insert(node.right, key, inserted)
        return node

    def _delete(self, node: Optional[Node], key: Any, deleted: list) -> Optional[Node]:
        # Base case: key not found in this branch.
        if node is None:
            return None
        # Search down the left or right subtree until key matches node.key.
        if key < node.key:
            node.left = self._delete(node.left, key, deleted)
        elif key > node.key:
            node.right = self._delete(node.right, key, deleted)
        else:
            deleted[0] = True
            # Case 1 (leaf) and Case 2 (one child): replace node by its only child
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # Case 3 (two children): copy inorder successor, then delete it
            successor = self._min_node(node.right)
            node.key = successor.key
            # Pass a throwaway flag because this deletion removes the duplicate successor only.
            node.right = self._delete(node.right, successor.key, [False])
        return node

    @staticmethod
    def _min_node(node: Node) -> Node:
        # Follow left pointers until no left child remains.
        while node.left is not None:
            node = node.left
        return node

    def _height(self, node: Optional[Node]) -> int:
        # Level-count convention: empty subtree has height 0, leaf has height 1.
        if node is None:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def _inorder(self, node: Optional[Node], out: List[Any]) -> None:
        # Visit left subtree, record key, then visit right subtree.
        if node is not None:
            self._inorder(node.left, out)
            out.append(node.key)
            self._inorder(node.right, out)

    def _preorder(self, node: Optional[Node], out: List[Any]) -> None:
        # Record key first, then recurse on left and right subtrees.
        if node is not None:
            out.append(node.key)
            self._preorder(node.left, out)
            self._preorder(node.right, out)

    def _postorder(self, node: Optional[Node], out: List[Any]) -> None:
        # Recurse on left and right subtrees before recording key.
        if node is not None:
            self._postorder(node.left, out)
            self._postorder(node.right, out)
            out.append(node.key)


def build(values) -> BinarySearchTree:
    # Convenience helper to populate a BST sequentially from an iterable of keys.
    tree = BinarySearchTree()
    for v in values:
        tree.insert(v)
    return tree


def demo() -> None:
    """Deterministic walkthrough of every operation."""
    print("=" * 55)
    print("  PRACTICAL 2(a): BINARY SEARCH TREE")
    print("=" * 55)

    values = [50, 30, 70, 20, 40, 60, 80, 65]
    tree = build(values)
    print("Inserted   :", values)
    print("Tree shape :")
    print("               50")
    print("            /      \\")
    print("          30        70")
    print("         /  \\      /  \\")
    print("       20    40  60    80")
    print("                   \\")
    print("                    65")
    print("Inorder    :", tree.inorder())
    print("Preorder   :", tree.preorder())
    print("Postorder  :", tree.postorder())
    print(f"Size={len(tree)}  Height={tree.height()}  Min={tree.minimum()}  Max={tree.maximum()}")

    print("\ninsert(40) duplicate ->", tree.insert(40))
    print("search(40)           ->", tree.search(40))
    print("search(45)           ->", tree.search(45))

    print("\ndelete(20) leaf      ->", tree.delete(20), "| inorder:", tree.inorder())
    print("delete(60) one child ->", tree.delete(60), "| inorder:", tree.inorder())
    print("delete(50) two child ->", tree.delete(50), "| inorder:", tree.inorder())
    print("new root after deleting 50 (inorder successor):", tree.root.key)
    print("Preorder now         :", tree.preorder())
    print("delete(99) missing   ->", tree.delete(99))


def self_check() -> None:
    """Assert-based tests for empty tree, duplicates and all deletion cases."""
    base = [50, 30, 70, 20, 40, 60, 80, 65]

    # Empty tree
    empty = BinarySearchTree()
    assert empty.is_empty() and len(empty) == 0 and empty.height() == 0
    assert empty.inorder() == [] and empty.preorder() == [] and empty.postorder() == []
    assert empty.search(10) is False and empty.delete(10) is False
    try:
        empty.minimum()
        raise AssertionError("minimum() on empty tree must raise")
    except ValueError:
        pass

    # Traversals and properties
    t = build(base)
    assert t.inorder() == [20, 30, 40, 50, 60, 65, 70, 80]
    assert t.preorder() == [50, 30, 20, 40, 70, 60, 65, 80]
    assert t.postorder() == [20, 40, 30, 65, 60, 80, 70, 50]
    assert (len(t), t.height(), t.minimum(), t.maximum()) == (8, 4, 20, 80)

    # Duplicates are rejected and size is unchanged
    assert t.insert(40) is False and t.insert(50) is False and len(t) == 8
    assert t.inorder().count(40) == 1

    # Delete a leaf
    t = build(base)
    assert t.delete(20) is True
    assert t.inorder() == [30, 40, 50, 60, 65, 70, 80] and t.root.left.left is None

    # Delete a node with one child (60 has only right child 65)
    t = build(base)
    assert t.delete(60) is True
    assert t.root.right.left.key == 65 and t.inorder() == [20, 30, 40, 50, 65, 70, 80]

    # Delete a node with two children (root 50 -> successor 60 takes its place)
    t = build(base)
    assert t.delete(50) is True
    assert t.root.key == 60 and t.root.right.left.key == 65
    assert t.inorder() == [20, 30, 40, 60, 65, 70, 80] and len(t) == 7

    # Deleting a missing key changes nothing
    assert t.delete(999) is False and len(t) == 7

    # Delete everything, in insertion order, back to empty
    t = build(base)
    for k in base:
        assert t.delete(k) and not t.search(k)
    assert t.is_empty() and len(t) == 0

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str) -> str:
    # Convert EOF/Ctrl+C into a clean exit sentinel instead of a traceback.
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def _ask_keys(prompt: str) -> Optional[List[int]]:
    """Reads one or more integers separated by spaces/commas; None if invalid."""
    # Allow comma- or space-separated batch input (e.g. "50, 30 70").
    tokens = _ask(prompt).replace(",", " ").split()
    if not tokens:
        print("  No value entered.")
        return None
    try:
        return [int(t) for t in tokens]
    except ValueError:
        print("  Invalid input. Keys must be integers, e.g. 50 30 70")
        return None


def _display(tree: BinarySearchTree) -> None:
    # Print summary metrics followed by the sideways ASCII tree representation.
    if tree.is_empty():
        print("  Tree is empty")
        return
    print(f"  Size={len(tree)}  Height={tree.height()}  "
          f"Min={tree.minimum()}  Max={tree.maximum()}")
    print("  Tree (rotated 90 degrees: root on the left, right subtree on top):")
    for line in tree.render():
        print("    " + line)


def menu() -> None:
    """Interactive BST menu; invalid input never raises."""
    options = ["Insert", "Delete", "Search", "Inorder", "Preorder", "Postorder",
               "Display", "Quick Demo", "Exit"]
    tree = BinarySearchTree()
    try:
        # Loop until the user selects Exit or closes standard input.
        while True:
            print("\n------ BINARY SEARCH TREE MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            # Dispatch menu choice to the corresponding BST operation.
            if choice == "1":
                keys = _ask_keys("Key(s) to insert: ")
                for key in keys or []:
                    status = "inserted" if tree.insert(key) else "duplicate, ignored"
                    print(f"  {key}: {status}")
            elif choice == "2":
                keys = _ask_keys("Key(s) to delete: ")
                for key in keys or []:
                    status = "deleted" if tree.delete(key) else "not found"
                    print(f"  {key}: {status}")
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
    # Support --demo for non-interactive verification, otherwise run self_check then interactive menu.
    parser = argparse.ArgumentParser(description="Practical 2(a): Binary Search Tree")
    parser.add_argument("--demo", action="store_true",
                        help="run demo() and self_check() without any input")
    args = parser.parse_args()
    if args.demo:
        demo()
        self_check()
    else:
        self_check()
        menu()


if __name__ == "__main__":
    main()
