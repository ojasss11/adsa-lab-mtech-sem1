"""
AVL Tree Implementation - Practical 3, Part A.

A self-balancing Binary Search Tree (BST) in which the heights of the two
child subtrees of every node differ by at most one.  After every insertion
the tree is rebalanced via single (LL, RR) or double (LR, RL) rotations so
that the balance-factor invariant is restored in O(log n) time.
"""

from __future__ import annotations

from typing import List, Optional


class AVLNode:
    """A single node in an AVL tree.

    Attributes:
        key: Integer payload stored at this node.
        left: Left child, or ``None`` if absent.
        right: Right child, or ``None`` if absent.
        height: Height of the subtree rooted at this node (leaf height = 1).
    """

    def __init__(
        self,
        key: int,
        left: Optional[AVLNode] = None,
        right: Optional[AVLNode] = None,
        height: int = 1,
    ) -> None:
        # Leaf nodes start with height 1; None represents height 0.
        self.key: int = key
        self.left: Optional[AVLNode] = left
        self.right: Optional[AVLNode] = right
        self.height: int = height


class AVLTree:
    """Production-grade AVL tree with insertion, rotation tracking, and display.

    Public Attributes:
        root: Root node of the tree (``None`` when empty).
        rotation_count: Cumulative number of single rotations performed
            since construction.  Double rotations (LR / RL) increment the
            counter twice - once per constituent single rotation.
    """

    def __init__(self) -> None:
        self.root: Optional[AVLNode] = None
        self.rotation_count: int = 0

    # ------------------------------------------------------------------
    # Private height / balance helpers
    # ------------------------------------------------------------------

    def _height(self, node: Optional[AVLNode]) -> int:
        """Return the height of *node*, treating ``None`` as height 0."""
        # Empty child contributes 0 so leaf height evaluates to 1.
        if node is None:
            return 0
        return node.height

    def _balance_factor(self, node: Optional[AVLNode]) -> int:
        """Return ``height(left) - height(right)`` for *node*.

        A positive value indicates a left-heavy subtree; a negative value
        indicates a right-heavy subtree.  Returns 0 for ``None``.
        """
        # Positive bf = left-heavy; negative bf = right-heavy; valid range is {-1, 0, 1}.
        if node is None:
            return 0
        return self._height(node.left) - self._height(node.right)

    def _update_height(self, node: AVLNode) -> None:
        """Recalculate and store the height of *node* from its children."""
        # Height is 1 + max height of left and right subtrees.
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    # ------------------------------------------------------------------
    # Rotations
    # ------------------------------------------------------------------

    def _rotate_left(self, z: AVLNode) -> AVLNode:
        """Perform a left (RR) rotation about *z* and return the new root.

        Before::

                z                          y
               / \\                       / \\
              T1  y         ->          z   T3
                 / \\                   / \\
                T2  T3                T1  T2

        Heights of *z* and *y* are updated; ``rotation_count`` is incremented.
        """
        assert z.right is not None, "left rotation requires a right child"
        # Capture right child (new subtree root) and its left subtree (relocated).
        y: AVLNode = z.right
        t2: Optional[AVLNode] = y.left

        # Perform rotation.
        y.left = z
        z.right = t2

        # Update heights bottom-up.
        self._update_height(z)
        self._update_height(y)

        # Count this single left rotation and return the new subtree root y.
        self.rotation_count += 1
        return y

    def _rotate_right(self, z: AVLNode) -> AVLNode:
        """Perform a right (LL) rotation about *z* and return the new root.

        Before::

                  z                      y
                 / \\                   / \\
                y   T3      ->         T1  z
               / \\                       / \\
              T1  T2                    T2  T3

        Heights of *z* and *y* are updated; ``rotation_count`` is incremented.
        """
        assert z.left is not None, "right rotation requires a left child"
        # Capture left child (new subtree root) and its right subtree (relocated).
        y: AVLNode = z.left
        t2: Optional[AVLNode] = y.right

        # Perform rotation.
        y.right = z
        z.left = t2

        # Update heights bottom-up.
        self._update_height(z)
        self._update_height(y)

        # Count this single right rotation and return the new subtree root y.
        self.rotation_count += 1
        return y

    # ------------------------------------------------------------------
    # Insertion
    # ------------------------------------------------------------------

    def insert(self, key: int) -> None:
        """Insert *key* into the tree, suppressing duplicates.

        After the BST placement the tree is rebalanced so that every node's
        balance factor remains in ``{-1, 0, 1}``.
        """
        # Delegate to recursive helper and update tree root after rebalancing.
        self.root = self._insert(self.root, key)

    def _insert(self, node: Optional[AVLNode], key: int) -> AVLNode:
        """Recursively insert *key* beneath *node* and rebalance.

        Args:
            node: Current subtree root (may be ``None``).
            key: Integer key to insert.

        Returns:
            The (possibly new) root of the subtree after insertion and
            rebalancing.
        """
        # --- Standard BST insertion ------------------------------------
        if node is None:
            return AVLNode(key)

        # Descend left or right according to BST ordering.
        if key < node.key:
            node.left = self._insert(node.left, key)
        elif key > node.key:
            node.right = self._insert(node.right, key)
        else:
            # Duplicate key - suppress; leave the tree unchanged.
            return node

        # --- Update height of the ancestor -----------------------------
        self._update_height(node)

        # --- Check balance and apply the appropriate rotation(s) -------
        balance: int = self._balance_factor(node)

        # Left-Left (LL) case: single right rotation.
        if balance > 1:
            assert node.left is not None
            if key < node.left.key:
                return self._rotate_right(node)
            # Left-Right (LR) case: left-rotate left child, then right-rotate.
            if key > node.left.key:
                node.left = self._rotate_left(node.left)
                return self._rotate_right(node)

        # Right-Right (RR) case: single left rotation.
        if balance < -1:
            assert node.right is not None
            if key > node.right.key:
                return self._rotate_left(node)
            # Right-Left (RL) case: right-rotate right child, then left-rotate.
            if key < node.right.key:
                node.right = self._rotate_right(node.right)
                return self._rotate_left(node)

        # Node is balanced (|bf| <= 1); no rotation required.
        return node

    # ------------------------------------------------------------------
    # Utility methods
    # ------------------------------------------------------------------

    def inorder(self) -> List[int]:
        """Return the keys of the tree in ascending (in-order) order."""
        result: List[int] = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node: Optional[AVLNode], result: List[int]) -> None:
        """Accumulate an in-order traversal into *result*."""
        # Standard Left -> Root -> Right traversal yields sorted ascending keys.
        if node is None:
            return
        self._inorder(node.left, result)
        result.append(node.key)
        self._inorder(node.right, result)

    def display(self) -> None:
        """Print an ASCII representation of the tree to stdout.

        Each node is rendered as ``key (h=<height>, bf=<balance_factor>)``.
        The right subtree is drawn above the root and the left subtree below,
        producing a sideways tree that is easy to read in a terminal.
        """
        # Accumulate formatted tree lines sideways, then print in one block.
        if self.root is None:
            print("(empty tree)")
            return
        lines: List[str] = []
        self._display(
            self.root,
            prefix="",
            is_left=True,
            is_root=True,
            lines=lines,
        )
        print("\n".join(lines))

    def _display(
        self,
        node: Optional[AVLNode],
        prefix: str,
        is_left: bool,
        is_root: bool,
        lines: List[str],
    ) -> None:
        """Recursively build ASCII lines for a sideways tree display.

        The right child is printed above the current node and the left child
        below it, which reads naturally in a top-to-bottom terminal dump.
        """
        if node is None:
            return

        # Draw right subtree first (appears above the current node).
        if node.right is not None:
            extension = "    " if (is_root or not is_left) else "|   "
            self._display(
                node.right,
                prefix + extension,
                False,
                False,
                lines,
            )

        # Choose ASCII branch connector matching root / left / right position.
        bf: int = self._balance_factor(node)
        if is_root:
            connector = ""
        elif is_left:
            connector = "\\-- "
        else:
            connector = "/-- "

        lines.append(
            f"{prefix}{connector}{node.key} "
            f"(h={node.height}, bf={bf})"
        )

        # Draw left subtree (appears below the current node).
        if node.left is not None:
            extension = "    " if (is_root or is_left) else "|   "
            self._display(
                node.left,
                prefix + extension,
                True,
                False,
                lines,
            )


# ----------------------------------------------------------------------
# Demonstration / test harness
# ----------------------------------------------------------------------

if __name__ == "__main__":
    TEST_SEQUENCE: List[int] = [10, 20, 30, 40, 50, 25]

    # Insert canonical sequence [10, 20, 30, 40, 50, 25] to exercise RR, LR, RL rotations.
    tree = AVLTree()
    for value in TEST_SEQUENCE:
        tree.insert(value)

    print("=" * 60)
    print("AVL Tree - Practical 3, Part A")
    print("=" * 60)
    print(f"Insertion sequence : {TEST_SEQUENCE}")
    print(f"Total rotations    : {tree.rotation_count}")

    # Display summary metrics and sideways tree structure.
    if tree.root is not None:
        print(f"Root data          : {tree.root.key}")
        print(f"Tree height        : {tree._height(tree.root)}")
        print(f"Balance factor     : {tree._balance_factor(tree.root)}")
    else:
        print("Root data          : (empty)")
        print("Tree height        : 0")
        print("Balance factor     : 0")

    print(f"In-order traversal : {tree.inorder()}")
    print("-" * 60)
    print("Visual tree representation:")
    print("-" * 60)
    tree.display()
    print("=" * 60)
