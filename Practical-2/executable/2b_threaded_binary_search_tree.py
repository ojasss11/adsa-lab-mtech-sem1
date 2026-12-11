"""Practical 2(b): Right-Threaded Binary Search Tree.

Aim:
    Implement a right (single) threaded Binary Search Tree in which every
    empty right pointer stores a thread to the node's inorder successor, and
    perform insertion, deletion and search, with inorder and preorder
    traversals that need no recursion or stack. Duplicate keys are rejected.

Complexity (n = number of nodes, h = height of the tree):
    insert / delete / search       : O(h) time -> O(log n) average, O(n) worst
    inorder / preorder traversal   : O(n) time, O(1) extra space (no stack)
    postorder traversal            : O(n) time, O(h) recursion over real children
    space                          : O(n) for nodes plus one boolean flag per node

Usage:
    python 2b_threaded_binary_search_tree.py           # self-check, then interactive menu
    python 2b_threaded_binary_search_tree.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
import sys
from typing import Any, Iterator, List, Optional


class ThreadedNode:
    # __slots__ avoids per-instance __dict__ overhead while storing child links and right_thread flag.
    __slots__ = ("key", "left", "right", "right_thread")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.left: Optional["ThreadedNode"] = None
        self.right: Optional["ThreadedNode"] = None
        # True  -> right points to the inorder successor (thread)
        # False -> right points to a real right child (or None for the maximum)
        self.right_thread = False


class ThreadedBST:
    """Right-threaded BST with unique keys and stackless inorder traversal."""

    def __init__(self) -> None:
        self.root: Optional[ThreadedNode] = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.root is None

    def insert(self, key: Any) -> bool:
        """Inserts key iteratively; returns False if it is a duplicate."""
        node = ThreadedNode(key)
        # Empty tree: root has no successor yet, so right=None and right_thread=False.
        if self.root is None:
            self.root = node
            self._size = 1
            return True

        current = self.root
        # Walk down until we locate an empty child slot (or a right thread acting as empty right child).
        while True:
            if key < current.key:
                if current.left is None:
                    # New left leaf: its successor is its parent
                    node.right = current
                    node.right_thread = True
                    current.left = node
                    break
                current = current.left
            elif key > current.key:
                # Treat right_thread=True as an absent right child so we never descend along a thread.
                if current.right is None or current.right_thread:
                    # New right leaf inherits the parent's thread
                    node.right = current.right
                    node.right_thread = current.right_thread
                    current.right = node
                    current.right_thread = False
                    break
                current = current.right
            else:
                # Duplicate key found; reject without modifying the tree.
                return False

        self._size += 1
        return True

    def search(self, key: Any) -> bool:
        # Iterative BST search; stop immediately if we would need to follow a right thread.
        current = self.root
        while current is not None:
            if key == current.key:
                return True
            if key < current.key:
                current = current.left
            elif current.right_thread:
                return False
            else:
                current = current.right
        return False

    @staticmethod
    def _leftmost(node: Optional[ThreadedNode]) -> Optional[ThreadedNode]:
        # Descend left pointers to find the smallest key in this subtree.
        if node is None:
            return None
        while node.left is not None:
            node = node.left
        return node

    def successor(self, node: ThreadedNode) -> Optional[ThreadedNode]:
        """Inorder successor in O(1) via a thread, else leftmost of right subtree."""
        # Thread gives direct O(1) jump; real right child requires finding its leftmost descendant.
        if node.right_thread:
            return node.right
        return self._leftmost(node.right)

    def __iter__(self) -> Iterator[Any]:
        """Stackless, non-recursive inorder traversal."""
        # Start at the minimum node, then advance via successor() using O(1) extra space.
        current = self._leftmost(self.root)
        while current is not None:
            yield current.key
            current = self.successor(current)

    def inorder(self) -> List[Any]:
        return list(self)

    def threads(self) -> List[tuple]:
        """(node, successor) pairs for every right pointer that is a thread."""
        # Walk in inorder and record every node whose right link is flagged as a thread.
        pairs = []
        current = self._leftmost(self.root)
        while current is not None:
            if current.right_thread:
                pairs.append((current.key, current.right.key))
            current = self.successor(current)
        return pairs

    def preorder(self) -> List[Any]:
        """Stackless preorder: after a node without a left child, follow
        threads up to the first ancestor that has a real right child."""
        out: List[Any] = []
        current = self.root
        while current is not None:
            out.append(current.key)
            # Visit left child immediately when available (Root -> Left).
            if current.left is not None:
                current = current.left
                continue
            # Otherwise climb right threads back to an ancestor with a real right subtree.
            while current is not None and current.right_thread:
                current = current.right
            # Step into that ancestor's real right child (or None after the rightmost node).
            current = current.right if current is not None else None
        return out

    def postorder(self) -> List[Any]:
        out: List[Any] = []

        # Recurse over real child edges only (skip right when right_thread is True).
        def walk(node: Optional[ThreadedNode]) -> None:
            if node is None:
                return
            walk(node.left)
            if not node.right_thread:
                walk(node.right)
            out.append(node.key)

        walk(self.root)
        return out

    def delete(self, key: Any) -> bool:
        """Deletes key while keeping every right thread correct; False if absent."""
        # Locate target node and its parent without descending along threads.
        parent, node = None, self.root
        while node is not None and node.key != key:
            parent = node
            if key < node.key:
                node = node.left
            elif node.right_thread:
                node = None
            else:
                node = node.right
        if node is None:
            return False

        # A real right child exists only when right is non-None and not a thread.
        has_real_right = node.right is not None and not node.right_thread
        if node.left is not None and has_real_right:
            # Two children: copy the inorder successor (leftmost of the right
            # subtree, which has no left child) into node, then unlink it
            succ_parent, succ = node, node.right
            while succ.left is not None:
                succ_parent, succ = succ, succ.left
            node.key = succ.key
            self._unlink_without_left(succ_parent, succ)
        elif node.left is not None:
            # Only a left child: the rightmost node of the left subtree threads
            # to node, so it must now thread to node's successor instead
            pred = node.left
            while not pred.right_thread:
                pred = pred.right
            pred.right = node.right
            pred.right_thread = node.right_thread
            self._replace_child(parent, node, node.left)
        else:
            # Leaf or right-child-only node: no left subtree can thread into node.
            self._unlink_without_left(parent, node)

        self._size -= 1
        return True

    def _unlink_without_left(self, parent: Optional[ThreadedNode],
                             node: ThreadedNode) -> None:
        """Removes a node with no left child (nothing threads to such a node)."""
        # Case A: node has a real right child -> promote it into node's slot.
        if node.right is not None and not node.right_thread:
            self._replace_child(parent, node, node.right)
        # Case B: node is a leaf and is the root -> tree becomes empty.
        elif parent is None:
            self.root = None
        # Case C: node is a left leaf -> parent's left child simply becomes None.
        elif parent.left is node:
            parent.left = None
        else:
            # node was parent's real right child; parent inherits node's thread
            parent.right = node.right
            parent.right_thread = node.right_thread

    def _replace_child(self, parent: Optional[ThreadedNode], old: ThreadedNode,
                       new: ThreadedNode) -> None:
        # Re-link parent (or root) from old child to new child.
        if parent is None:
            self.root = new
        elif parent.left is old:
            parent.left = new
        else:
            parent.right = new

    def render(self) -> List[str]:
        """Sideways drawing over real child links; threads shown as '~> successor'."""
        lines: List[str] = []

        # Reverse inorder over real links so right subtree renders on top and left on bottom.
        def walk(node: Optional[ThreadedNode], depth: int) -> None:
            if node is None:
                return
            if not node.right_thread:
                walk(node.right, depth + 1)
            thread = f"  ~> {node.right.key}" if node.right_thread else ""
            lines.append("    " * depth + str(node.key) + thread)
            walk(node.left, depth + 1)

        walk(self.root, 0)
        return lines


def build(values) -> ThreadedBST:
    tree = ThreadedBST()
    for v in values:
        tree.insert(v)
    return tree


def demo() -> None:
    """Deterministic walkthrough of insertion, threads and traversal."""
    print("=" * 55)
    print("  PRACTICAL 2(b): RIGHT-THREADED BINARY SEARCH TREE")
    print("=" * 55)

    values = [50, 30, 70, 20, 40, 60, 80]
    tree = build(values)
    print("Inserted          :", values)
    print("Tree shape        :")
    print("                      50")
    print("                   /      \\")
    print("                 30        70")
    print("                /  \\      /  \\")
    print("              20    40  60    80")
    print("Threads (node -> inorder successor):")
    for node, succ in tree.threads():
        print(f"    {node} -> {succ}")
    print("    80 -> None (largest key, no successor)")

    print("\nInorder (no recursion, no stack):", tree.inorder())
    print("insert(40) duplicate ->", tree.insert(40))
    print("search(60)           ->", tree.search(60))
    print("search(65)           ->", tree.search(65))

    print("Preorder (stackless)             :", tree.preorder())
    print("Postorder                        :", tree.postorder())

    tree.insert(65)
    print("\nAfter insert(65)  :", tree.inorder())
    print("Threads now       :", tree.threads())

    print("\ndelete(20) leaf      ->", tree.delete(20), "| threads:", tree.threads())
    print("delete(60) one child ->", tree.delete(60), "| threads:", tree.threads())
    print("delete(50) two child ->", tree.delete(50), "| new root:", tree.root.key)
    print("Inorder now          :", tree.inorder())
    print("Threads now          :", tree.threads())
    print("delete(99) missing   ->", tree.delete(99))


def _threads_valid(tree: ThreadedBST) -> bool:
    """Every thread targets the true inorder successor; only the maximum
    node has neither a real right child nor a thread."""
    keys = tree.inorder()
    successor_of = dict(zip(keys, keys[1:]))
    nodes = []

    # Collect all reachable nodes via real child edges only.
    def collect(node: Optional[ThreadedNode]) -> None:
        if node is not None:
            nodes.append(node)
            collect(node.left)
            if not node.right_thread:
                collect(node.right)

    collect(tree.root)
    if len(nodes) != len(tree) or keys != sorted(keys):
        return False
    # Verify every thread points to the exact next key in sorted order.
    for node in nodes:
        if node.right_thread:
            if node.right is None or successor_of.get(node.key) != node.right.key:
                return False
        elif node.right is None and node.key != keys[-1]:
            return False
    return True


def self_check() -> None:
    """Assert-based tests for empty tree, duplicates, threads, deletion cases
    and stackless traversal."""
    # Empty tree
    empty = ThreadedBST()
    assert empty.is_empty() and len(empty) == 0
    assert empty.inorder() == [] and empty.threads() == [] and empty.search(1) is False

    # Single node: no thread, right is None
    one = build([10])
    assert one.inorder() == [10] and one.root.right is None and not one.root.right_thread

    # Sample tree: sorted inorder and correct threads
    t = build([50, 30, 70, 20, 40, 60, 80])
    assert t.inorder() == [20, 30, 40, 50, 60, 70, 80]
    assert t.threads() == [(20, 30), (40, 50), (60, 70)]
    assert all(t.search(k) for k in (20, 30, 40, 50, 60, 70, 80))
    assert not any(t.search(k) for k in (0, 25, 45, 65, 90))

    # Duplicates are rejected and size is unchanged
    assert t.insert(40) is False and t.insert(50) is False and len(t) == 7
    assert t.inorder().count(40) == 1

    # Every thread must point to the true inorder successor
    keys = [41, 17, 88, 3, 29, 64, 95, 12, 50, 72, 33, 7]
    t = build(keys)
    ordered = sorted(keys)
    successor_of = dict(zip(ordered, ordered[1:]))
    for node, succ in t.threads():
        assert successor_of[node] == succ
    assert t.inorder() == ordered

    # Stackless inorder: a 300-node left-skewed chain (every right pointer is a
    # thread) is traversed with the recursion limit far below the tree height
    chain = build(range(299, -1, -1))
    assert len(chain.threads()) == 299
    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(50)
    try:
        result = chain.inorder()
    finally:
        sys.setrecursionlimit(old_limit)
    assert result == list(range(300))

    # Preorder is stackless too; postorder recurses over real children only
    base = [50, 30, 70, 20, 40, 60, 80]
    t = build(base)
    assert t.preorder() == [50, 30, 20, 40, 70, 60, 80]
    assert t.postorder() == [20, 40, 30, 60, 80, 70, 50]
    sys.setrecursionlimit(50)
    try:
        result = chain.preorder()
    finally:
        sys.setrecursionlimit(old_limit)
    assert result == list(range(299, -1, -1))

    # Empty-tree delete and traversals
    assert empty.delete(5) is False and empty.preorder() == [] and empty.postorder() == []

    # Delete a leaf that is a left child (20): parent's left becomes None
    t = build(base)
    assert t.delete(20) and t.root.left.left is None and _threads_valid(t)
    # Delete a leaf that is a right child (40): parent 30 inherits thread to 50
    assert t.delete(40) and t.root.left.right_thread and t.root.left.right.key == 50
    assert t.inorder() == [30, 50, 60, 70, 80] and _threads_valid(t)

    # Delete a node with only a left child (20 -> 10); 10 now threads to 30
    t = build(base + [10])
    assert t.delete(20) and t.root.left.left.key == 10
    assert t.root.left.left.right.key == 30 and _threads_valid(t)

    # Delete a node with only a right child (60 -> 65)
    t = build(base + [65])
    assert t.delete(60) and t.root.right.left.key == 65 and _threads_valid(t)

    # Delete a node with two children (root 50 -> successor 60)
    t = build(base)
    assert t.delete(50) and t.root.key == 60 and len(t) == 6
    assert t.inorder() == [20, 30, 40, 60, 70, 80] and _threads_valid(t)
    assert t.delete(999) is False and len(t) == 6

    # Randomised but seeded insert/delete sequence against a reference set
    rng = random.Random(7)
    t, reference = ThreadedBST(), set()
    for _ in range(3000):
        key = rng.randint(0, 60)
        if rng.random() < 0.55:
            assert t.insert(key) == (key not in reference)
            reference.add(key)
        else:
            assert t.delete(key) == (key in reference)
            reference.discard(key)
        assert t.inorder() == sorted(reference) and _threads_valid(t)

    # Delete everything back to empty
    t = build(base)
    for k in base:
        assert t.delete(k) and not t.search(k) and _threads_valid(t)
    assert t.is_empty() and len(t) == 0

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str) -> str:
    # Convert EOF/Ctrl+C into _EndOfInput so the interactive loop exits cleanly.
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def _ask_keys(prompt: str) -> Optional[List[int]]:
    """Reads one or more integers separated by spaces/commas; None if invalid."""
    # Split space- or comma-separated integers from a single prompt line.
    tokens = _ask(prompt).replace(",", " ").split()
    if not tokens:
        print("  No value entered.")
        return None
    try:
        return [int(t) for t in tokens]
    except ValueError:
        print("  Invalid input. Keys must be integers, e.g. 50 30 70")
        return None


def _display(tree: ThreadedBST) -> None:
    # Show node count, active thread pairs, and rotated tree diagram.
    if tree.is_empty():
        print("  Tree is empty")
        return
    print(f"  Size={len(tree)}  Threads={tree.threads()}")
    print("  Tree (rotated 90 degrees: root on the left, right subtree on top;")
    print("        '~> k' is a right thread to inorder successor k):")
    for line in tree.render():
        print("    " + line)


def menu() -> None:
    """Interactive threaded-BST menu; invalid input never raises."""
    options = ["Insert", "Delete", "Search", "Inorder (stackless)", "Preorder (stackless)",
               "Postorder", "Display", "Quick Demo", "Exit"]
    tree = ThreadedBST()
    try:
        # Repeat menu prompt until Exit or input termination.
        while True:
            print("\n------ RIGHT-THREADED BST MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            # Dispatch user selection to the corresponding threaded-BST operation.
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
    # Run non-interactive demo + tests with --demo, or self_check followed by menu by default.
    parser = argparse.ArgumentParser(description="Practical 2(b): Right-Threaded BST")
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
