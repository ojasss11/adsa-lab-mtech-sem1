"""
Red-Black Tree Implementation - Practical 3, Part B.

A self-balancing Binary Search Tree that maintains five colouring invariants
so that every simple path from a node to a descendant leaf contains the
same number of BLACK nodes.  Insertions run in O(log n) and are repaired
by a combination of recolouring and rotations (Cases 1-3).

Designed as a standalone, importable module for external runners and GUI
front-ends: all public surface is typed, side-effect free (aside from
``display``), and free of I/O outside the ``__main__`` harness.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

# ---------------------------------------------------------------------------
# Colour constants
# ---------------------------------------------------------------------------

RED: str = "RED"
BLACK: str = "BLACK"


class RBNode:
    """A single node in a Red-Black Tree.

    Attributes:
        key: Integer payload (sentinel NIL uses a sentinel key of 0).
        color: ``RED`` or ``BLACK``.
        left: Left child (points at the tree NIL sentinel when absent).
        right: Right child (points at the tree NIL sentinel when absent).
        parent: Parent pointer (NIL sentinel for the root / empty links).
    """

    def __init__(
        self,
        key: int,
        color: str = RED,
        left: Optional[RBNode] = None,
        right: Optional[RBNode] = None,
        parent: Optional[RBNode] = None,
    ) -> None:
        self.key: int = key
        self.color: str = color
        self.left: Optional[RBNode] = left
        self.right: Optional[RBNode] = right
        self.parent: Optional[RBNode] = parent

    def __repr__(self) -> str:
        return f"RBNode(key={self.key!r}, color={self.color!r})"


class RedBlackTree:
    """Production-grade Red-Black Tree with insertion fix-up and metrics.

    Public Attributes:
        NIL: Shared BLACK sentinel representing all external null leaves.
        root: Root of the tree (equals ``NIL`` when empty).
        rotation_count: Cumulative single rotations performed.
        recolor_count: Cumulative individual colour assignments performed
            during fix-up (Case-1 parent/uncle/grandparent recolours and
            Case-3 colour swaps, plus the final root-to-BLACK ensure).
    """

    def __init__(self) -> None:
        # Shared BLACK sentinel.  Self-linked so pointer walks never see None.
        self.NIL: RBNode = RBNode(key=0, color=BLACK)
        self.NIL.left = self.NIL
        self.NIL.right = self.NIL
        self.NIL.parent = self.NIL

        # Start with an empty tree pointing at NIL and zeroed metric counters.
        self.root: RBNode = self.NIL
        self.rotation_count: int = 0
        self.recolor_count: int = 0

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _is_nil(self, node: Optional[RBNode]) -> bool:
        """Return ``True`` if *node* is the shared NIL sentinel."""
        return node is self.NIL

    def _recolor(self, node: RBNode, color: str) -> None:
        """Assign *color* to *node* and count the change when it differs."""
        # Only count actual colour transitions so redundant assignments stay free.
        if node.color != color:
            node.color = color
            self.recolor_count += 1

    def _child(self, node: RBNode, side: str) -> RBNode:
        """Return a non-Optional child reference (left or right)."""
        child: Optional[RBNode] = node.left if side == "left" else node.right
        assert child is not None
        return child

    def _parent_of(self, node: RBNode) -> RBNode:
        """Return a non-Optional parent reference."""
        assert node.parent is not None
        return node.parent

    # ------------------------------------------------------------------
    # Rotations
    # ------------------------------------------------------------------

    def _rotate_left(self, x: RBNode) -> None:
        """Left-rotate about *x*, preserving parent/child links.

        Before::

                x                          y
               / \\                       / \\
              a   y         ->          x   c
                 / \\                   / \\
                b   c                 a   b

        Increments ``rotation_count`` by one.
        """
        # Promote y = x.right into x's position; x becomes y.left.
        y: RBNode = self._child(x, "right")
        assert not self._is_nil(y), "left rotation requires a non-NIL right child"

        # Turn y's left subtree into x's right subtree.
        x.right = y.left
        left_of_y: RBNode = self._child(y, "left")
        if not self._is_nil(left_of_y):
            left_of_y.parent = x

        # Link y to x's former parent.
        y.parent = x.parent
        x_parent: RBNode = self._parent_of(x)
        if self._is_nil(x_parent):
            self.root = y
        elif x is x_parent.left:
            x_parent.left = y
        else:
            x_parent.right = y

        # Put x on y's left.
        y.left = x
        x.parent = y

        # Track cumulative single rotations for viva / GUI metrics.
        self.rotation_count += 1

    def _rotate_right(self, y: RBNode) -> None:
        """Right-rotate about *y*, preserving parent/child links.

        Before::

                  y                      x
                 / \\                   / \\
                x   c      ->         a   y
               / \\                       / \\
              a   b                     b   c

        Increments ``rotation_count`` by one.
        """
        # Promote x = y.left into y's position; y becomes x.right.
        x: RBNode = self._child(y, "left")
        assert not self._is_nil(x), "right rotation requires a non-NIL left child"

        # Turn x's right subtree into y's left subtree.
        y.left = x.right
        right_of_x: RBNode = self._child(x, "right")
        if not self._is_nil(right_of_x):
            right_of_x.parent = y

        # Link x to y's former parent.
        x.parent = y.parent
        y_parent: RBNode = self._parent_of(y)
        if self._is_nil(y_parent):
            self.root = x
        elif y is y_parent.left:
            y_parent.left = x
        else:
            y_parent.right = x

        # Put y on x's right.
        x.right = y
        y.parent = x

        # Track cumulative single rotations for viva / GUI metrics.
        self.rotation_count += 1

    # ------------------------------------------------------------------
    # Insertion
    # ------------------------------------------------------------------

    def insert(self, key: int) -> None:
        """Insert *key* into the tree, suppressing duplicates.

        The new node is coloured RED and then repaired by
        :meth:`_fix_insert` so that all five Red-Black properties hold.
        """
        # Iterative BST descent tracking parent; return immediately on duplicate keys.
        parent: RBNode = self.NIL
        current: RBNode = self.root

        while not self._is_nil(current):
            parent = current
            if key < current.key:
                current = self._child(current, "left")
            elif key > current.key:
                current = self._child(current, "right")
            else:
                # Duplicate key - suppress.
                return

        # New nodes enter as RED with NIL leaves so black-height (Property 5) stays intact.
        node = RBNode(
            key=key,
            color=RED,
            left=self.NIL,
            right=self.NIL,
            parent=parent,
        )

        # Splice the new RED leaf under its parent (or make it root if tree was empty).
        if self._is_nil(parent):
            self.root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node

        # Repair any consecutive-RED violation (Property 4) up to the root.
        self._fix_insert(node)

    def _fix_insert(self, node: RBNode) -> None:
        """Restore Red-Black invariants after inserting a RED *node*.

        Enforces the five Red-Black properties:

        1. Every node is RED or BLACK.
        2. The root is BLACK.
        3. Every NIL leaf is BLACK.
        4. A RED node has two BLACK children (no two consecutive REDs).
        5. Every path from a node to its descendant leaves has the same
           number of BLACK nodes.

        Cases (CLRS):

        * **Case 1** - Uncle is RED: recolour parent, uncle, and
          grandparent; continue upward from the grandparent.
        * **Case 2** - Uncle is BLACK and *node* forms a triangle with
          its parent: rotate *node* toward the grandparent to produce a
          line configuration (falls through into Case 3).
        * **Case 3** - Uncle is BLACK and *node* forms a line: rotate
          the grandparent and swap parent / grandparent colours.
        """
        # Loop while parent is RED (Property 4 violation: RED child under RED parent).
        while not self._is_nil(node.parent) and self._parent_of(node).color == RED:
            parent: RBNode = self._parent_of(node)
            grandparent: RBNode = self._parent_of(parent)
            assert not self._is_nil(grandparent), (
                "RED parent of a non-root node must have a grandparent"
            )

            # Left branch: parent is grandparent's left child, so uncle is right child.
            if parent is grandparent.left:
                uncle: RBNode = self._child(grandparent, "right")

                # Case 1: RED uncle -> recolour and climb.
                if uncle.color == RED:
                    self._recolor(parent, BLACK)
                    self._recolor(uncle, BLACK)
                    self._recolor(grandparent, RED)
                    node = grandparent
                    continue

                # Case 2: BLACK uncle, triangle (node is right child).
                if node is parent.right:
                    node = parent
                    self._rotate_left(node)
                    parent = self._parent_of(node)
                    grandparent = self._parent_of(parent)

                # Case 3: BLACK uncle, line (node is left child).
                self._recolor(parent, BLACK)
                self._recolor(grandparent, RED)
                self._rotate_right(grandparent)
            else:
                # Symmetric cases where parent is the right child.
                uncle = self._child(grandparent, "left")

                # Case 1: RED uncle -> recolour and climb.
                if uncle.color == RED:
                    self._recolor(parent, BLACK)
                    self._recolor(uncle, BLACK)
                    self._recolor(grandparent, RED)
                    node = grandparent
                    continue

                # Case 2: BLACK uncle, triangle (node is left child).
                if node is parent.left:
                    node = parent
                    self._rotate_right(node)
                    parent = self._parent_of(node)
                    grandparent = self._parent_of(parent)

                # Case 3: BLACK uncle, line (node is right child).
                self._recolor(parent, BLACK)
                self._recolor(grandparent, RED)
                self._rotate_left(grandparent)

        # Property 2: root must always be BLACK.
        self._recolor(self.root, BLACK)

    # ------------------------------------------------------------------
    # Black-height
    # ------------------------------------------------------------------

    def black_height(self, node: Optional[RBNode] = None) -> int:
        """Return the black-height of *node* (default: the tree root).

        Black-height is the number of BLACK nodes on any simple path from
        *node* (inclusive of *node* when BLACK, exclusive of NIL) down to
        a NIL leaf.  A strict assertion verifies that every left and right
        path yields the same value, enforcing Red-Black Property 5.

        Raises:
            AssertionError: If left and right black-heights disagree.
        """
        if node is None:
            node = self.root
        return self._black_height(node)

    def _black_height(self, node: RBNode) -> int:
        """Recursively compute black-height with a Property-5 assertion."""
        # Post-order verification: NIL contributes 0; both subtrees must match in black-height.
        if self._is_nil(node):
            return 0

        left_bh: int = self._black_height(self._child(node, "left"))
        right_bh: int = self._black_height(self._child(node, "right"))

        assert left_bh == right_bh, (
            f"Property 5 violated at key={node.key}: "
            f"left black-height={left_bh}, right black-height={right_bh}"
        )

        # Count this node toward black-height only if it is BLACK (Property 5).
        contribution: int = 1 if node.color == BLACK else 0
        return left_bh + contribution

    # ------------------------------------------------------------------
    # Traversal / display
    # ------------------------------------------------------------------

    def inorder(self) -> List[Tuple[int, str]]:
        """Return ``(key, color)`` pairs in ascending key order."""
        result: List[Tuple[int, str]] = []
        self._inorder(self.root, result)
        return result

    def _inorder(
        self,
        node: RBNode,
        result: List[Tuple[int, str]],
    ) -> None:
        """Accumulate an in-order walk of non-NIL nodes into *result*."""
        # Base case: skip shared NIL sentinel leaves.
        if self._is_nil(node):
            return
        self._inorder(self._child(node, "left"), result)
        result.append((node.key, node.color))
        self._inorder(self._child(node, "right"), result)

    def display(self) -> None:
        """Print an ASCII sideways tree to stdout.

        Each node is rendered as ``key [COLOR]``.  The right subtree is
        drawn above the root and the left subtree below it.
        """
        if self._is_nil(self.root):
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
        node: RBNode,
        prefix: str,
        is_left: bool,
        is_root: bool,
        lines: List[str],
    ) -> None:
        """Recursively build ASCII lines for the sideways tree display."""
        # Base case: NIL leaves are not rendered.
        if self._is_nil(node):
            return
        # Right child first (appears above the current node).
        right: RBNode = self._child(node, "right")
        if not self._is_nil(right):
            extension = "    " if (is_root or not is_left) else "|   "
            self._display(right, prefix + extension, False, False, lines)

        if is_root:
            connector = ""
        elif is_left:
            connector = "\\-- "
        else:
            connector = "/-- "

        lines.append(f"{prefix}{connector}{node.key} [{node.color}]")

        # Left child (appears below the current node).
        left: RBNode = self._child(node, "left")
        if not self._is_nil(left):
            extension = "    " if (is_root or is_left) else "|   "
            self._display(left, prefix + extension, True, False, lines)


# ----------------------------------------------------------------------
# Demonstration / test harness
# ----------------------------------------------------------------------

if __name__ == "__main__":
    TEST_SEQUENCE: List[int] = [10, 20, 30, 40, 50, 25]

    # Insert canonical sequence and verify rotation/recolor counts and black-height.
    tree = RedBlackTree()
    for value in TEST_SEQUENCE:
        tree.insert(value)

    print("=" * 60)
    print("Red-Black Tree - Practical 3, Part B")
    print("=" * 60)
    print(f"Insertion sequence : {TEST_SEQUENCE}")
    print(f"Total rotations    : {tree.rotation_count}")
    print(f"Total recolors     : {tree.recolor_count}")

    if not tree._is_nil(tree.root):
        print(f"Root key           : {tree.root.key}")
        print(f"Root color         : {tree.root.color}")
        print(f"Black-height       : {tree.black_height()}")
    else:
        print("Root key           : (empty)")
        print("Root color         : (n/a)")
        print("Black-height       : 0")

    print(f"In-order traversal : {tree.inorder()}")
    print("-" * 60)
    print("Visual tree representation:")
    print("-" * 60)
    tree.display()
    print("=" * 60)
