#!/usr/bin/env python3
"""
Binary Search Tree (BST) — Tkinter Visualizer
=============================================

What this program does (in plain English):
    1. Stores numbers in a Binary Search Tree (left = smaller, right = larger).
    2. Lets you Insert, Delete, Search, and Clear the tree from a GUI.
    3. Draws the tree on a canvas as circles (nodes) connected by lines (edges).
    4. Animates inserts, deletes, and layout shifts with non-blocking after() frames.
    5. Pulses a glow ring when Search finds a node.
    6. Shows status messages and Inorder / Preorder / Postorder results.

How to run:
    python bst.py
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
# __future__ annotations lets us write modern type hints like Optional[Node]
# even if some older tooling reads the file.
from __future__ import annotations

# math is used for easing curves and the Search pulse-ring radius.
import math

# tkinter is Python's built-in GUI toolkit (no pip install needed).
# We import the main module as "tk" and some themed widgets from ttk.
import tkinter as tk
from tkinter import ttk, messagebox

# typing helpers tell readers (and editors) what kinds of values we expect.
from typing import Callable, Dict, List, Optional, Set, Tuple


# ===========================================================================
# PART 1 — The data structure: Node + BinarySearchTree
# ===========================================================================
# Think of the tree like a family tree of numbers:
#   - Each "Node" is one circle holding one number (the key).
#   - Each node can have at most TWO children: left and right.
#   - LEFT child is ALWAYS smaller than the parent.
#   - RIGHT child is ALWAYS larger than the parent.
# That rule is the "BST property". It makes searching fast.


class Node:
    """One box in the tree: a number plus links to left/right children.

    Beginner picture:
        Node(50)
         /    \\
      left   right
     (None)  (None)   <-- empty until we insert more keys
    """

    # __slots__ saves a little memory by fixing which attributes exist.
    # Beginners can ignore this; it does not change how the tree works.
    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        # The number stored in this node (example: 50).
        self.key: int = key

        # Pointers to child nodes. None means "no child on this side yet".
        self.left: Optional[Node] = None
        self.right: Optional[Node] = None

    def __repr__(self) -> str:
        # Helps when printing a node during debugging: Node(50)
        return f"Node({self.key!r})"


class BinarySearchTree:
    """The whole tree: owns the root and provides insert/delete/search/etc.

    Public methods you will use from the GUI:
        insert(key)   -> True if added, False if duplicate
        delete(key)   -> True if removed, False if not found
        search(key)   -> True if present, False otherwise
        clear()       -> wipe the entire tree
        inorder()     -> sorted list  (Left, Root, Right)
        preorder()    -> root-first   (Root, Left, Right)
        postorder()   -> root-last    (Left, Right, Root)
    """

    def __init__(self) -> None:
        # _root is the top of the tree. None means the tree is empty.
        self._root: Optional[Node] = None

        # How many nodes are currently stored (updated on insert/delete/clear).
        self._size: int = 0

    # ------------------------------------------------------------------
    # Simple helpers / properties
    # ------------------------------------------------------------------

    @property
    def root(self) -> Optional[Node]:
        """Return the top node, or None if the tree has no nodes."""
        return self._root

    @property
    def size(self) -> int:
        """Return how many keys are currently in the tree."""
        return self._size

    def is_empty(self) -> bool:
        """True when there is nothing in the tree yet."""
        return self._root is None

    def clear(self) -> None:
        """Remove every node. After this, the tree is empty again."""
        # In Python, dropping the root reference is enough: unused nodes
        # are cleaned up automatically by the garbage collector.
        self._root = None
        self._size = 0

    # ------------------------------------------------------------------
    # Key validation — only plain integers are allowed as BST keys
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_key(key: object) -> int:
        """Check that *key* is a real int (not float, not bool, not text).

        Why reject bool?
            In Python, True is technically a subclass of int (True == 1).
            Allowing True/False as keys would be confusing in a learning tool,
            so we reject them on purpose.
        """
        if isinstance(key, bool) or not isinstance(key, int):
            raise TypeError(
                f"BST keys must be integers, got {type(key).__name__!r}"
            )
        return key

    # ------------------------------------------------------------------
    # INSERT — place a new key into the correct BST position
    # ------------------------------------------------------------------

    def insert(self, key: int) -> bool:
        """Insert *key* into the tree.

        Step-by-step idea:
            1. If the tree is empty, the new key becomes the root. Done.
            2. Otherwise start at the root and walk down:
                 - if key < current → go LEFT
                 - if key > current → go RIGHT
                 - if key == current → duplicate → do nothing, return False
            3. When you find an empty (None) child slot, put the new node there.

        Returns:
            True  → key was inserted
            False → key already existed (duplicates not allowed)
        """
        # Make sure the caller passed a proper integer.
        key = self._validate_key(key)

        # Special case: empty tree → new node is the root.
        if self._root is None:
            self._root = Node(key)
            self._size = 1
            return True

        # Walk down from the root until we find where the key belongs.
        current = self._root
        while True:
            if key < current.key:
                # New key is smaller → it belongs somewhere on the LEFT.
                if current.left is None:
                    # Empty left slot → attach the new node here.
                    current.left = Node(key)
                    self._size += 1
                    return True
                # Slot occupied → keep walking left.
                current = current.left

            elif key > current.key:
                # New key is larger → it belongs somewhere on the RIGHT.
                if current.right is None:
                    current.right = Node(key)
                    self._size += 1
                    return True
                current = current.right

            else:
                # key == current.key → already in the tree. Reject duplicate.
                return False

    # ------------------------------------------------------------------
    # SEARCH — ask "is this key in the tree?"
    # ------------------------------------------------------------------

    def search(self, key: int) -> bool:
        """Return True if *key* exists, otherwise False.

        Same walking idea as insert, but we never create nodes:
            go left if smaller, right if larger, stop when equal or None.
        """
        key = self._validate_key(key)

        current = self._root
        while current is not None:
            if key < current.key:
                current = current.left      # look on the smaller side
            elif key > current.key:
                current = current.right     # look on the larger side
            else:
                return True                 # found an exact match
        return False                        # walked off the tree → not found

    # ------------------------------------------------------------------
    # DELETE — remove a key (3 classic cases)
    # ------------------------------------------------------------------

    def delete(self, key: int) -> bool:
        """Delete *key* from the tree if it exists.

        Three situations after we find the node:
            Case 1 — Leaf (0 children):
                Just remove it (replace with None).
            Case 2 — One child:
                Replace the node with that single child.
            Case 3 — Two children:
                Copy the *inorder successor* (smallest key in the right
                subtree) into this node, then delete that successor node.
                Why? The successor keeps the BST property intact.

        Returns:
            True if something was deleted, False if the key was missing.
        """
        key = self._validate_key(key)

        # Nothing to delete in an empty tree.
        if self._root is None:
            return False

        # Recursive helper returns the (possibly new) subtree root + a flag.
        self._root, deleted = self._delete_recursive(self._root, key)
        if deleted:
            self._size -= 1
        return deleted

    def _delete_recursive(
        self, node: Optional[Node], key: int
    ) -> Tuple[Optional[Node], bool]:
        """Recursively find and delete *key* inside the subtree rooted at *node*.

        Returns:
            (new_subtree_root, was_deleted)
            The caller replaces its child/root link with new_subtree_root.
        """
        # Base case: we walked off the tree → key is not here.
        if node is None:
            return None, False

        # Still searching: go left or right depending on comparisons.
        if key < node.key:
            node.left, deleted = self._delete_recursive(node.left, key)
            return node, deleted
        if key > node.key:
            node.right, deleted = self._delete_recursive(node.right, key)
            return node, deleted

        # ---- Found the node to delete (key == node.key) ----

        # Case 1 & 2a: no left child → promote the right child (may be None).
        if node.left is None:
            return node.right, True

        # Case 2b: no right child → promote the left child.
        if node.right is None:
            return node.left, True

        # Case 3: two children.
        # Find the smallest key in the RIGHT subtree (inorder successor).
        successor = self._min_node(node.right)

        # Copy successor's value into the current node (we "become" successor).
        node.key = successor.key

        # Now delete the successor from the right subtree (it is a leaf or
        # has only a right child, so that delete is simpler).
        node.right, _ = self._delete_recursive(node.right, successor.key)
        return node, True

    @staticmethod
    def _min_node(node: Node) -> Node:
        """Return the leftmost node in a subtree (the smallest key there).

        Used by delete Case 3 to find the inorder successor.
        """
        # Keep going left until there is no further left child.
        while node.left is not None:
            node = node.left
        return node

    # ------------------------------------------------------------------
    # TRAVERSALS — visit every node in a useful order
    # ------------------------------------------------------------------

    def inorder(self) -> List[int]:
        """Left → Root → Right. For a BST this produces sorted ascending keys."""
        result: List[int] = []
        self._inorder(self._root, result)
        return result

    def preorder(self) -> List[int]:
        """Root → Left → Right. Useful for copying / serializing the shape."""
        result: List[int] = []
        self._preorder(self._root, result)
        return result

    def postorder(self) -> List[int]:
        """Left → Right → Root. Useful when you must process children first."""
        result: List[int] = []
        self._postorder(self._root, result)
        return result

    def _inorder(self, node: Optional[Node], result: List[int]) -> None:
        # Recursion pattern: do left, then visit me, then do right.
        if node is not None:
            self._inorder(node.left, result)
            result.append(node.key)
            self._inorder(node.right, result)

    def _preorder(self, node: Optional[Node], result: List[int]) -> None:
        # Visit me first, then explore left, then right.
        if node is not None:
            result.append(node.key)
            self._preorder(node.left, result)
            self._preorder(node.right, result)

    def _postorder(self, node: Optional[Node], result: List[int]) -> None:
        # Explore both sides first, visit me last.
        if node is not None:
            self._postorder(node.left, result)
            self._postorder(node.right, result)
            result.append(node.key)

    # ------------------------------------------------------------------
    # Extra helpers (height / text display / dunder methods)
    # ------------------------------------------------------------------

    def height(self) -> int:
        """Longest path length from root to a leaf. Empty tree → -1."""
        return self._height(self._root)

    def _height(self, node: Optional[Node]) -> int:
        # Base case: empty subtree has height -1 so a single root node has height 0.
        if node is None:
            return -1
        return 1 + max(self._height(node.left), self._height(node.right))

    def display(self) -> str:
        """Text picture of the tree (rotated), handy for CLI/debug prints."""
        if self._root is None:
            return "(empty tree)"
        lines: List[str] = []
        self._display(self._root, 0, lines)
        return "\n".join(lines)

    def _display(self, node: Optional[Node], level: int, lines: List[str]) -> None:
        # Print right subtree first so the text looks like a sideways tree.
        if node is not None:
            self._display(node.right, level + 1, lines)
            lines.append("    " * level + str(node.key))
            self._display(node.left, level + 1, lines)

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: object) -> bool:
        # Enables:  if 50 in tree:
        try:
            return self.search(key)  # type: ignore[arg-type]
        except TypeError:
            return False

    def __repr__(self) -> str:
        return f"BinarySearchTree(size={self._size}, inorder={self.inorder()})"


# ===========================================================================
# PART 2 — Animated Tkinter GUI visualizer
# ===========================================================================
# Layout sketch:
#
#   +--------------------------------------------------+
#   |  [key entry]  Insert  Delete  Search  Clear      |  ← flat control panel
#   +--------------------------------------------------+
#   |                                                  |
#   |     animated canvas (moving / fading nodes)      |  ← visualization
#   |                                                  |
#   +--------------------------------------------------+
#   | Status + Inorder / Preorder / Postorder          |  ← feedback
#   +--------------------------------------------------+
#
# Animation idea (beginner version):
#   Tkinter's mainloop() must NEVER be blocked by time.sleep().
#   Instead we schedule tiny steps with window.after(ms, callback).
#   Each step moves circles a little closer to their targets.
#   That keeps the UI responsive while things look smooth.


class BSTVisualizerApp:
    """Main application window: polished, animated BST canvas + controls.

    What this class owns:
        - Widgets (entry, flat buttons, canvas, status labels)
        - Persistent canvas item IDs for each node (so we can move them)
        - A non-blocking animation loop driven by ``window.after(...)``
    """

    # ---- Layout / size ----
    NODE_RADIUS = 24
    LEVEL_GAP = 78
    WINDOW_MIN_W = 960
    WINDOW_MIN_H = 660

    # ---- Modern palette (flat, teal-forward — not purple/glow defaults) ----
    BG = "#E8EEF1"                 # window background
    CANVAS_BG = "#F4F7F8"          # drawing surface
    CARD_BG = "#FFFFFF"
    TEXT_MUTED = "#5A6A72"
    NODE_BASE = "#1F6F63"          # deep teal body
    NODE_MID = "#2A8F80"           # mid teal ring (fake gradient)
    NODE_HIGHLIGHT = "#7BC4B5"     # light teal "inner shine"
    NODE_SHADOW = "#0F3D37"        # soft contact shadow under the node
    NODE_OUTLINE = "#164F47"
    NODE_TEXT = "#FFFFFF"
    EDGE_COLOR = "#7A8B94"
    DELETE_COLOR = "#C62828"       # red while a node is exiting
    PULSE_COLOR = "#E07A3D"        # Search glow-ring color
    ACCENT_INSERT = "#1F6F63"
    ACCENT_DELETE = "#C62828"
    ACCENT_SEARCH = "#C45C26"
    ACCENT_CLEAR = "#455A64"

    # ---- Animation timing (milliseconds). Small steps = non-blocking. ----
    FRAME_MS = 16                  # ~60 FPS frame budget
    MOVE_MS = 380                  # existing nodes slide to new layout
    FADE_IN_MS = 320               # new node grows from radius 0 → full
    FADE_OUT_MS = 280              # deleted node turns red and shrinks away
    PULSE_MS = 420                 # one expand/contract cycle for Search
    PULSE_COUNT = 3                # play the glow ring this many times

    def __init__(self, root: tk.Tk) -> None:
        """Build the window, create an empty BST, and show the empty canvas."""
        self.window = root
        self.window.title("Binary Search Tree Visualizer")
        self.window.minsize(self.WINDOW_MIN_W, self.WINDOW_MIN_H)
        self.window.configure(bg=self.BG)

        # The actual data structure the GUI will modify.
        self.tree = BinarySearchTree()

        # ---- Visual state (persistent across frames) ----
        # Each key maps to a small dict describing its canvas pieces + pose:
        #   {
        #     "x", "y", "r",
        #     "shadow", "base", "mid", "shine", "text",   # canvas item ids
        #   }
        self._nodes: Dict[int, Dict[str, object]] = {}

        # Edge canvas ids keyed by (parent_key, child_key).
        self._edges: Dict[Tuple[int, int], int] = {}

        # Target layout positions computed from the current BST shape.
        self._layout: Dict[int, Tuple[float, float]] = {}

        # True while an insert/delete/clear/search animation is running.
        # Buttons are disabled during this so actions do not pile up.
        self._busy = False

        # after() job ids so we can cancel stale animations if needed.
        self._anim_job: Optional[str] = None
        self._pulse_job: Optional[str] = None
        self._pulse_ring_id: Optional[int] = None

        # Placeholder text id shown when the tree is empty.
        self._empty_text_id: Optional[int] = None

        # Build every UI section from top to bottom.
        self._build_styles()
        self._build_header()
        self._build_controls()
        self._build_canvas()
        self._build_status_and_traversals()

        self._show_empty_message()
        self._set_status("Ready. Enter an integer key and choose an action.")
        self._refresh_traversals()

        # Enter key in the box = Insert shortcut.
        self.key_entry.bind("<Return>", lambda _event: self.on_insert())

    # ------------------------------------------------------------------
    # UI construction — modern flat look
    # ------------------------------------------------------------------

    def _build_styles(self) -> None:
        """Configure ttk styles for a flat, modern control strip."""
        style = ttk.Style()
        # Use 'clam' theme so custom button background colors render consistently across platforms.
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        # Label and frame styles matching the flat teal/slate palette.
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 17), background=self.BG, foreground="#1A2B32")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), background=self.BG, foreground=self.TEXT_MUTED)
        style.configure("Panel.TFrame", background=self.BG)
        style.configure("Card.TFrame", background=self.CARD_BG)
        style.configure("Status.TLabel", font=("Segoe UI", 10), background=self.CARD_BG, foreground="#1F6F63")
        style.configure("Trav.TLabel", font=("Consolas", 10), background=self.CARD_BG, foreground="#243038")
        style.configure("Stats.TLabel", font=("Segoe UI", 10), background=self.BG, foreground=self.TEXT_MUTED)

        # Flat colored action buttons (clam theme respects background).
        for name, color, active in (
            ("Insert.TButton", self.ACCENT_INSERT, "#2A8F80"),
            ("Delete.TButton", self.ACCENT_DELETE, "#E53935"),
            ("Search.TButton", self.ACCENT_SEARCH, "#D9773A"),
            ("Clear.TButton", self.ACCENT_CLEAR, "#607D8B"),
        ):
            style.configure(
                name,
                font=("Segoe UI Semibold", 10),
                foreground="#FFFFFF",
                background=color,
                borderwidth=0,
                focuscolor=color,
                padding=(14, 8),
            )
            style.map(
                name,
                background=[("active", active), ("disabled", "#B0BEC5")],
                foreground=[("disabled", "#ECEFF1")],
            )

    def _build_header(self) -> None:
        """Top title bar explaining what the app is."""
        # Top banner frame anchored full-width above the controls.
        header = ttk.Frame(self.window, style="Panel.TFrame", padding=(20, 14, 20, 4))
        header.pack(fill=tk.X)

        ttk.Label(header, text="Binary Search Tree Visualizer", style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(
            header,
            text="Animated · Left = smaller  ·  Right = larger  ·  No duplicate keys",
            style="Sub.TLabel",
        ).pack(anchor=tk.W, pady=(2, 0))

    def _build_controls(self) -> None:
        """Row of: Key entry + Insert / Delete / Search / Clear buttons."""
        panel = ttk.Frame(self.window, style="Panel.TFrame", padding=(20, 12))
        panel.pack(fill=tk.X)

        # Key input field focused on startup for rapid consecutive insertions.
        ttk.Label(panel, text="Key", style="Sub.TLabel").pack(side=tk.LEFT, padx=(0, 8))

        self.key_var = tk.StringVar()
        self.key_entry = ttk.Entry(panel, textvariable=self.key_var, width=12, font=("Segoe UI", 11))
        self.key_entry.pack(side=tk.LEFT, padx=(0, 14))
        self.key_entry.focus_set()

        # Keep button refs so we can disable them during animations.
        self.btn_insert = ttk.Button(panel, text="Insert", style="Insert.TButton", command=self.on_insert)
        self.btn_delete = ttk.Button(panel, text="Delete", style="Delete.TButton", command=self.on_delete)
        self.btn_search = ttk.Button(panel, text="Search", style="Search.TButton", command=self.on_search)
        self.btn_clear = ttk.Button(panel, text="Clear Tree", style="Clear.TButton", command=self.on_clear)

        for btn in (self.btn_insert, self.btn_delete, self.btn_search, self.btn_clear):
            btn.pack(side=tk.LEFT, padx=4)

        self.stats_var = tk.StringVar(value="Nodes: 0  ·  Height: -1")
        ttk.Label(panel, textvariable=self.stats_var, style="Stats.TLabel").pack(side=tk.RIGHT)

    def _build_canvas(self) -> None:
        """Create the drawing area for animated nodes and edges."""
        # Expanding container so the drawing canvas claims all remaining vertical/horizontal space.
        frame = ttk.Frame(self.window, style="Panel.TFrame", padding=(20, 4, 20, 4))
        frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            frame,
            background=self.CANVAS_BG,
            highlightthickness=0,
            bd=0,
        )
        # Soft border using a thin outline rectangle redrawn on resize if needed.
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Resize → recompute layout targets (snap if idle, retarget if busy).
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _build_status_and_traversals(self) -> None:
        """Bottom white card: status line + traversal outputs."""
        # Bottom summary card displaying operation feedback and live traversal strings.
        card = ttk.Frame(self.window, style="Card.TFrame", padding=(18, 14, 18, 16))
        card.pack(fill=tk.X, padx=20, pady=(6, 18))

        self.status_var = tk.StringVar(value="")
        ttk.Label(card, textvariable=self.status_var, style="Status.TLabel").pack(anchor=tk.W)

        ttk.Separator(card, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        self.inorder_var = tk.StringVar(value="Inorder   : (empty)")
        self.preorder_var = tk.StringVar(value="Preorder  : (empty)")
        self.postorder_var = tk.StringVar(value="Postorder : (empty)")

        ttk.Label(card, textvariable=self.inorder_var, style="Trav.TLabel").pack(anchor=tk.W)
        ttk.Label(card, textvariable=self.preorder_var, style="Trav.TLabel").pack(anchor=tk.W, pady=(2, 0))
        ttk.Label(card, textvariable=self.postorder_var, style="Trav.TLabel").pack(anchor=tk.W, pady=(2, 0))

    # ------------------------------------------------------------------
    # Busy / input helpers
    # ------------------------------------------------------------------

    def _set_busy(self, busy: bool) -> None:
        """Lock or unlock the control buttons while an animation plays."""
        self._busy = busy
        state = tk.DISABLED if busy else tk.NORMAL
        for btn in (self.btn_insert, self.btn_delete, self.btn_search, self.btn_clear):
            btn.configure(state=state)
        # Keep typing available, but Enter is ignored while busy via handlers.

    def _read_key(self) -> Optional[int]:
        """Read the entry box and convert it to an int (or show an error)."""
        # Strip whitespace and reject empty or non-integer text before touching the BST.
        raw = self.key_var.get().strip()
        if not raw:
            self._set_status("Please enter an integer key first.")
            messagebox.showwarning("Missing key", "Type an integer in the Key box, then try again.")
            return None
        try:
            return int(raw)
        except ValueError:
            self._set_status(f"Invalid key {raw!r} — integers only.")
            messagebox.showerror("Invalid key", f"'{raw}' is not a valid integer.")
            return None

    def _set_status(self, message: str) -> None:
        """Update the bottom status line."""
        self.status_var.set(f"Status: {message}")

    def _refresh_traversals(self) -> None:
        """Recompute Inorder / Preorder / Postorder + node stats."""
        if self.tree.is_empty():
            self.inorder_var.set("Inorder   : (empty)")
            self.preorder_var.set("Preorder  : (empty)")
            self.postorder_var.set("Postorder : (empty)")
        else:
            arrow = " → "
            self.inorder_var.set("Inorder   : " + arrow.join(map(str, self.tree.inorder())))
            self.preorder_var.set("Preorder  : " + arrow.join(map(str, self.tree.preorder())))
            self.postorder_var.set("Postorder : " + arrow.join(map(str, self.tree.postorder())))

        self.stats_var.set(f"Nodes: {self.tree.size}  ·  Height: {self.tree.height()}")

    def _clear_entry_focus(self) -> None:
        """Clear the key box and put the cursor back for the next action."""
        self.key_var.set("")
        self.key_entry.focus_set()

    # ------------------------------------------------------------------
    # Button handlers
    # ------------------------------------------------------------------

    def on_insert(self) -> None:
        """Insert: mutate the BST, then animate movers + fade-in the new node."""
        # Ignore clicks/Enter while another animation is in progress.
        if self._busy:
            return

        key = self._read_key()
        if key is None:
            return

        # Snapshot current on-screen positions BEFORE the tree changes.
        old_pos = {k: (float(v["x"]), float(v["y"])) for k, v in self._nodes.items()}

        inserted = self.tree.insert(key)
        if not inserted:
            self._set_status(f"Node {key} already exists — duplicates are not allowed.")
            self._clear_entry_focus()
            return

        self._cancel_pulse()
        self._hide_empty_message()
        self._set_status(f"Node {key} inserted.")
        self._refresh_traversals()
        self._clear_entry_focus()

        # New layout targets for every key now in the tree.
        new_layout = self._compute_layout()

        # Create the new node invisible (radius 0) at its final spot.
        tx, ty = new_layout[key]
        self._create_node_visual(key, tx, ty, radius=0.0)

        # Existing keys keep their old coordinates as the animation start.
        for k, (ox, oy) in old_pos.items():
            if k in self._nodes:
                self._nodes[k]["x"] = ox
                self._nodes[k]["y"] = oy
                self._place_node(k)

        self._rebuild_edges()
        self._run_transition(
            new_layout,
            grow_keys={key},
            shrink_keys=set(),
            on_done=None,
        )

    def on_delete(self) -> None:
        """Delete: shrink the victim (red), then slide survivors to new spots.

        Case 3 (two children) is handled automatically by the layout:
        the successor key keeps its canvas object and slides into the
        deleted node's former structural position — smooth replacement.
        """
        # Guard against overlapping animations, empty tree, or missing key.
        if self._busy:
            return

        if self.tree.is_empty():
            self._set_status("Tree is empty — nothing to delete.")
            return

        key = self._read_key()
        if key is None:
            return

        if not self.tree.search(key):
            self._set_status(f"Node {key} not found.")
            self._clear_entry_focus()
            return

        self._cancel_pulse()
        self._set_status(f"Node {key} deleted.")
        self._clear_entry_focus()

        # Phase 1 — paint the doomed node red and shrink it away.
        # We have NOT deleted from the BST yet so other nodes stay put.
        old_pos = {k: (float(v["x"]), float(v["y"])) for k, v in self._nodes.items()}

        def after_shrink() -> None:
            # Phase 2 — actually remove from the data structure.
            self.tree.delete(key)
            self._destroy_node_visual(key)
            self._refresh_traversals()

            if self.tree.is_empty():
                self._clear_all_visuals()
                self._show_empty_message()
                self._set_busy(False)
                return

            new_layout = self._compute_layout()
            # Survivors start from where they currently are on screen.
            for k, (ox, oy) in old_pos.items():
                if k in self._nodes:
                    self._nodes[k]["x"] = ox
                    self._nodes[k]["y"] = oy
                    self._place_node(k)

            self._rebuild_edges()
            self._run_transition(
                new_layout,
                grow_keys=set(),
                shrink_keys=set(),
                on_done=None,
            )

        # Tint the victim red, then shrink. Callback runs Phase 2.
        self._tint_node(key, self.DELETE_COLOR)
        self._run_transition(
            # Keep layout fixed during shrink (targets = current positions).
            {k: (float(v["x"]), float(v["y"])) for k, v in self._nodes.items()},
            grow_keys=set(),
            shrink_keys={key},
            on_done=after_shrink,
        )

    def on_search(self) -> None:
        """Search: if found, play an oscillating pulse ring around the node (3×)."""
        # Prevent starting a search pulse during an active transition.
        if self._busy:
            return

        if self.tree.is_empty():
            self._set_status("Tree is empty — nothing to search.")
            return

        key = self._read_key()
        if key is None:
            return

        if not self.tree.search(key):
            self._cancel_pulse()
            self._set_status(f"Node {key} not found.")
            self.key_entry.focus_set()
            return

        if key not in self._nodes:
            self._set_status(f"Node {key} found (visual not ready yet).")
            return

        self._set_status(f"Node {key} found.")
        self.key_entry.focus_set()
        self._start_pulse(key)

    def on_clear(self) -> None:
        """Clear Tree: shrink every node away, then wipe the BST."""
        if self._busy:
            return

        if self.tree.is_empty():
            self._set_status("Tree is already empty.")
            return

        confirm = messagebox.askyesno("Clear tree", "Delete ALL nodes from the tree?")
        if not confirm:
            self._set_status("Clear cancelled.")
            return

        self._cancel_pulse()
        self._set_status("Tree cleared.")
        keys = set(self._nodes.keys())

        # Tint all red, shrink all, then clear data + visuals.
        for k in keys:
            self._tint_node(k, self.DELETE_COLOR)

        def after_clear_anim() -> None:
            self.tree.clear()
            self._clear_all_visuals()
            self._show_empty_message()
            self._refresh_traversals()
            self._set_busy(False)

        self._run_transition(
            {k: (float(v["x"]), float(v["y"])) for k, v in self._nodes.items()},
            grow_keys=set(),
            shrink_keys=keys,
            on_done=after_clear_anim,
        )

    # ------------------------------------------------------------------
    # Layout math
    # ------------------------------------------------------------------

    def _compute_layout(self) -> Dict[int, Tuple[float, float]]:
        """Return a fresh key → (x, y) map for the current tree shape."""
        layout: Dict[int, Tuple[float, float]] = {}
        if self.tree.is_empty():
            return layout

        # Anchor root at horizontal center and halve horizontal spread at each depth.
        width = max(self.canvas.winfo_width(), 1)
        root = self.tree.root
        assert root is not None
        self._fill_layout(root, width / 2, 44, max(width / 4, 70), layout)
        return layout

    def _fill_layout(
        self,
        node: Optional[Node],
        x: float,
        y: float,
        offset: float,
        layout: Dict[int, Tuple[float, float]],
    ) -> None:
        """Recursively assign screen coordinates (same idea as before)."""
        # Base case: empty child branch.
        if node is None:
            return
        # Record node's target center, then halve horizontal offset (clamped at 32px) for children.
        layout[node.key] = (x, y)
        child_y = y + self.LEVEL_GAP
        child_offset = max(offset / 2, 32)
        if node.left is not None:
            self._fill_layout(node.left, x - offset, child_y, child_offset, layout)
        if node.right is not None:
            self._fill_layout(node.right, x + offset, child_y, child_offset, layout)

    def _on_canvas_resize(self, _event: tk.Event) -> None:
        """Keep the tree centered when the window size changes."""
        if self.tree.is_empty():
            self._show_empty_message()
            return
        if self._busy:
            # Mid-animation: only update the target layout; the loop will catch up.
            self._layout = self._compute_layout()
            return
        # Idle: snap everything to the new centered layout instantly.
        self._layout = self._compute_layout()
        for key, (x, y) in self._layout.items():
            if key in self._nodes:
                self._nodes[key]["x"] = x
                self._nodes[key]["y"] = y
                self._nodes[key]["r"] = float(self.NODE_RADIUS)
                self._place_node(key)
        self._rebuild_edges()

    # ------------------------------------------------------------------
    # Canvas visuals — layered teal nodes (fake gradient + shadow)
    # ------------------------------------------------------------------

    def _show_empty_message(self) -> None:
        """Friendly placeholder when there are no nodes yet."""
        self._hide_empty_message()
        w = max(self.canvas.winfo_width(), 1)
        h = max(self.canvas.winfo_height(), 1)
        self._empty_text_id = self.canvas.create_text(
            w / 2,
            h / 2,
            text="Tree is empty\nInsert a key to begin",
            fill="#90A4AE",
            font=("Segoe UI", 14),
            justify=tk.CENTER,
        )

    def _hide_empty_message(self) -> None:
        if self._empty_text_id is not None:
            self.canvas.delete(self._empty_text_id)
            self._empty_text_id = None

    def _create_node_visual(self, key: int, x: float, y: float, radius: float) -> None:
        """Build a modern node: soft shadow + stacked teal ovals + label.

        Tkinter canvas ovals cannot do real CSS gradients, so we stack a few
        circles with slightly different colors to fake depth / inner shine.
        """
        r = max(radius, 0.01)
        # Shadow sits a couple pixels down-right for a subtle lift.
        shadow = self.canvas.create_oval(
            x - r + 2, y - r + 3, x + r + 2, y + r + 3,
            fill=self.NODE_SHADOW, outline="", width=0, tags=("node", f"n{key}"),
        )
        base = self.canvas.create_oval(
            x - r, y - r, x + r, y + r,
            fill=self.NODE_BASE, outline=self.NODE_OUTLINE, width=2,
            tags=("node", f"n{key}"),
        )
        # Mid ring slightly smaller — reads as a soft radial gradient.
        mid_r = r * 0.78
        mid = self.canvas.create_oval(
            x - mid_r, y - mid_r, x + mid_r, y + mid_r,
            fill=self.NODE_MID, outline="", width=0, tags=("node", f"n{key}"),
        )
        # Shine oval nudged up-left to suggest a light source.
        shine_r = r * 0.38
        shine = self.canvas.create_oval(
            x - shine_r - r * 0.22, y - shine_r - r * 0.28,
            x + shine_r - r * 0.22, y + shine_r - r * 0.28,
            fill=self.NODE_HIGHLIGHT, outline="", width=0, tags=("node", f"n{key}"),
        )
        text = self.canvas.create_text(
            x, y, text=str(key), fill=self.NODE_TEXT,
            font=("Segoe UI Semibold", 11), tags=("node", f"n{key}"),
        )

        self._nodes[key] = {
            "x": x, "y": y, "r": radius,
            "shadow": shadow, "base": base, "mid": mid, "shine": shine, "text": text,
        }
        # Keep text readable even when radius is tiny during fade-in.
        if radius < 4:
            self.canvas.itemconfigure(text, state=tk.HIDDEN)

    def _destroy_node_visual(self, key: int) -> None:
        """Delete all canvas pieces belonging to one key."""
        visual = self._nodes.pop(key, None)
        if visual is None:
            return
        for part in ("shadow", "base", "mid", "shine", "text"):
            self.canvas.delete(visual[part])

    def _clear_all_visuals(self) -> None:
        """Remove every node and edge from the canvas state."""
        for key in list(self._nodes.keys()):
            self._destroy_node_visual(key)
        for edge_id in self._edges.values():
            self.canvas.delete(edge_id)
        self._edges.clear()
        self._layout.clear()

    def _place_node(self, key: int) -> None:
        """Move / resize a node's layered ovals to match its current x,y,r."""
        v = self._nodes[key]
        x, y, r = float(v["x"]), float(v["y"]), max(float(v["r"]), 0.01)

        self.canvas.coords(v["shadow"], x - r + 2, y - r + 3, x + r + 2, y + r + 3)
        self.canvas.coords(v["base"], x - r, y - r, x + r, y + r)

        mid_r = r * 0.78
        self.canvas.coords(v["mid"], x - mid_r, y - mid_r, x + mid_r, y + mid_r)

        shine_r = r * 0.38
        self.canvas.coords(
            v["shine"],
            x - shine_r - r * 0.22, y - shine_r - r * 0.28,
            x + shine_r - r * 0.22, y + shine_r - r * 0.28,
        )
        self.canvas.coords(v["text"], x, y)

        # Hide the number while the circle is still tiny (fade-in / fade-out).
        self.canvas.itemconfigure(
            v["text"],
            state=tk.NORMAL if r >= 4 else tk.HIDDEN,
        )

    def _tint_node(self, key: int, color: str) -> None:
        """Recolor a node (used for the red deletion transition)."""
        v = self._nodes.get(key)
        if v is None:
            return
        self.canvas.itemconfigure(v["base"], fill=color, outline=color)
        self.canvas.itemconfigure(v["mid"], fill=color)
        self.canvas.itemconfigure(v["shine"], fill=color)

    def _restore_node_style(self, key: int) -> None:
        """Put a node back to the normal teal gradient look."""
        v = self._nodes.get(key)
        if v is None:
            return
        self.canvas.itemconfigure(v["base"], fill=self.NODE_BASE, outline=self.NODE_OUTLINE)
        self.canvas.itemconfigure(v["mid"], fill=self.NODE_MID)
        self.canvas.itemconfigure(v["shine"], fill=self.NODE_HIGHLIGHT)

    def _parent_child_pairs(self) -> List[Tuple[int, int]]:
        """Collect every (parent, child) edge from the live BST."""
        pairs: List[Tuple[int, int]] = []

        # Recursive DFS over the live BST to collect all parent-to-child line pairs.
        def walk(node: Optional[Node]) -> None:
            if node is None:
                return
            if node.left is not None:
                pairs.append((node.key, node.left.key))
                walk(node.left)
            if node.right is not None:
                pairs.append((node.key, node.right.key))
                walk(node.right)

        walk(self.tree.root)
        return pairs

    def _rebuild_edges(self) -> None:
        """Create / update / delete edge lines to match the current tree links.

        Edges are drawn UNDER nodes (lower canvas stack) and use a thicker
        stroke. Tkinter softens wider lines on many platforms (looks smoother).
        """
        needed = set(self._parent_child_pairs())

        # Remove obsolete edges.
        for pair in list(self._edges.keys()):
            if pair not in needed:
                self.canvas.delete(self._edges.pop(pair))

        # Add / refresh remaining edges from current visual centers.
        for parent, child in needed:
            if parent not in self._nodes or child not in self._nodes:
                continue
            x1, y1 = float(self._nodes[parent]["x"]), float(self._nodes[parent]["y"])
            x2, y2 = float(self._nodes[child]["x"]), float(self._nodes[child]["y"])
            if (parent, child) in self._edges:
                self.canvas.coords(self._edges[(parent, child)], x1, y1, x2, y2)
            else:
                # width=3 reads cleaner; create first so we can lower below nodes.
                eid = self.canvas.create_line(
                    x1, y1, x2, y2,
                    fill=self.EDGE_COLOR, width=3, capstyle=tk.ROUND, joinstyle=tk.ROUND,
                    tags=("edge",),
                )
                self._edges[(parent, child)] = eid

        # Keep edges under node artwork.
        self.canvas.tag_lower("edge")
        self.canvas.tag_raise("node")

    def _sync_edge_coords(self) -> None:
        """Update edge endpoints to follow moving nodes each animation frame."""
        for (parent, child), eid in self._edges.items():
            if parent not in self._nodes or child not in self._nodes:
                continue
            x1, y1 = float(self._nodes[parent]["x"]), float(self._nodes[parent]["y"])
            x2, y2 = float(self._nodes[child]["x"]), float(self._nodes[child]["y"])
            self.canvas.coords(eid, x1, y1, x2, y2)

    # ------------------------------------------------------------------
    # Animation engine — non-blocking after() loop
    # ------------------------------------------------------------------

    @staticmethod
    def _ease(t: float) -> float:
        """Smoothstep easing: slow start, fast middle, soft landing (0..1)."""
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def _cancel_anim_job(self) -> None:
        """Stop a scheduled transition frame if one is pending."""
        if self._anim_job is not None:
            try:
                self.window.after_cancel(self._anim_job)
            except tk.TclError:
                pass
            self._anim_job = None

    def _run_transition(
        self,
        targets: Dict[int, Tuple[float, float]],
        grow_keys: Set[int],
        shrink_keys: Set[int],
        on_done: Optional[Callable[[], None]],
    ) -> None:
        """Animate position / radius changes frame-by-frame.

        Args:
            targets:     where each surviving key should end up (x, y)
            grow_keys:   keys that fade in (radius 0 → NODE_RADIUS)
            shrink_keys: keys that fade out (radius → 0), often after turning red
            on_done:     optional callback when the whole transition finishes

        Performance note:
            We never call time.sleep(). Each frame schedules the next with
            ``after(FRAME_MS, ...)`` so Tk's event loop (clicks, redraws)
            stays alive — the UI does not freeze.
        """
        self._cancel_anim_job()
        self._set_busy(True)
        self._layout = dict(targets)

        # Record starting poses so we can interpolate toward the end pose.
        starts: Dict[int, Tuple[float, float, float]] = {}
        ends: Dict[int, Tuple[float, float, float]] = {}

        for key, visual in self._nodes.items():
            sx, sy, sr = float(visual["x"]), float(visual["y"]), float(visual["r"])
            starts[key] = (sx, sy, sr)

            if key in shrink_keys:
                # Shrink in place (or toward its target if provided).
                tx, ty = targets.get(key, (sx, sy))
                ends[key] = (tx, ty, 0.0)
            elif key in grow_keys:
                tx, ty = targets[key]
                ends[key] = (tx, ty, float(self.NODE_RADIUS))
            else:
                tx, ty = targets.get(key, (sx, sy))
                ends[key] = (tx, ty, float(self.NODE_RADIUS))

        # Duration: take the longest of the active effects.
        duration = self.MOVE_MS
        if grow_keys:
            duration = max(duration, self.FADE_IN_MS)
        if shrink_keys:
            duration = max(duration, self.FADE_OUT_MS)

        started = [None]  # mutable box so the nested frame can set it once

        def frame() -> None:
            # Query Tcl's monotonic millisecond clock to keep animation speed FPS-independent.
            now = self.window.tk.call("clock", "milliseconds")
            if started[0] is None:
                started[0] = int(now)
            elapsed = int(now) - int(started[0])
            t = self._ease(elapsed / duration if duration else 1.0)

            # Interpolate every node's x, y, and radius.
            for key in list(self._nodes.keys()):
                if key not in starts or key not in ends:
                    continue
                sx, sy, sr = starts[key]
                ex, ey, er = ends[key]
                self._nodes[key]["x"] = sx + (ex - sx) * t
                self._nodes[key]["y"] = sy + (ey - sy) * t
                self._nodes[key]["r"] = sr + (er - sr) * t
                self._place_node(key)

            self._sync_edge_coords()

            if elapsed < duration:
                # Schedule the next tiny step — this is the non-blocking loop.
                self._anim_job = self.window.after(self.FRAME_MS, frame)
            else:
                # Snap exactly to final values so rounding error disappears.
                self._anim_job = None
                for key in list(self._nodes.keys()):
                    if key in ends:
                        ex, ey, er = ends[key]
                        self._nodes[key]["x"] = ex
                        self._nodes[key]["y"] = ey
                        self._nodes[key]["r"] = er
                        self._place_node(key)
                        if key not in shrink_keys:
                            self._restore_node_style(key)
                self._sync_edge_coords()

                # Hand control to the next phase (e.g. delete Phase 2) if any.
                if on_done is not None:
                    on_done()
                else:
                    self._set_busy(False)

        frame()

    # ------------------------------------------------------------------
    # Search pulse — expanding ring that plays 3 times
    # ------------------------------------------------------------------

    def _cancel_pulse(self) -> None:
        """Remove any active Search glow ring / pending pulse frames."""
        if self._pulse_job is not None:
            try:
                self.window.after_cancel(self._pulse_job)
            except tk.TclError:
                pass
            self._pulse_job = None
        if self._pulse_ring_id is not None:
            self.canvas.delete(self._pulse_ring_id)
            self._pulse_ring_id = None

    def _start_pulse(self, key: int) -> None:
        """Draw an expanding/contracting ring around *key*, repeated PULSE_COUNT times."""
        self._cancel_pulse()
        if key not in self._nodes:
            return

        self._set_busy(True)
        cycles_left = [self.PULSE_COUNT]

        def one_cycle() -> None:
            # Stop pulsing if the target node was removed or all PULSE_COUNT cycles finished.
            if key not in self._nodes or cycles_left[0] <= 0:
                self._cancel_pulse()
                self._set_busy(False)
                return

            cycles_left[0] -= 1
            started = [None]

            # Fresh ring each cycle (outline-only oval).
            if self._pulse_ring_id is not None:
                self.canvas.delete(self._pulse_ring_id)
            cx = float(self._nodes[key]["x"])
            cy = float(self._nodes[key]["y"])
            base_r = float(self.NODE_RADIUS)
            self._pulse_ring_id = self.canvas.create_oval(
                cx - base_r, cy - base_r, cx + base_r, cy + base_r,
                outline=self.PULSE_COLOR, width=3, tags=("pulse",),
            )
            self.canvas.tag_raise("pulse")

            def pulse_frame() -> None:
                if key not in self._nodes or self._pulse_ring_id is None:
                    self._cancel_pulse()
                    self._set_busy(False)
                    return

                now = int(self.window.tk.call("clock", "milliseconds"))
                if started[0] is None:
                    started[0] = now
                elapsed = now - int(started[0])
                # 0 → 1 over PULSE_MS; use a sine bump for expand then settle.
                u = min(1.0, elapsed / self.PULSE_MS)
                # Radius grows then the stroke fades by shrinking width.
                grow = math.sin(u * math.pi)  # 0 → 1 → 0
                ring_r = base_r + 10 + 16 * grow
                cx = float(self._nodes[key]["x"])
                cy = float(self._nodes[key]["y"])
                self.canvas.coords(
                    self._pulse_ring_id,
                    cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r,
                )
                # Width oscillates a little for a "glow" feel without true alpha.
                self.canvas.itemconfigure(
                    self._pulse_ring_id,
                    width=max(1, int(4 * (1.0 - u * 0.65))),
                )

                if elapsed < self.PULSE_MS:
                    self._pulse_job = self.window.after(self.FRAME_MS, pulse_frame)
                else:
                    self.canvas.delete(self._pulse_ring_id)
                    self._pulse_ring_id = None
                    if cycles_left[0] > 0:
                        # Brief pause, then the next of the 3 pulses.
                        self._pulse_job = self.window.after(60, one_cycle)
                    else:
                        self._pulse_job = None
                        self._set_busy(False)

            pulse_frame()

        one_cycle()


# ===========================================================================
# PART 3 — Program entry point
# ===========================================================================

def main() -> None:
    """Create the Tk window, attach our visualizer app, and start the event loop.

    Tkinter works like this:
        1. Make a root window (tk.Tk).
        2. Build widgets / bind buttons (done inside BSTVisualizerApp).
        3. Call mainloop() — this waits for clicks/keys forever until you close
           the window. Button handlers schedule animations with after(), so the
           loop stays free to process the next frame / click.
    """
    root = tk.Tk()
    BSTVisualizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    # If someone runs:  python bst.py
    # we start the GUI. KeyboardInterrupt is rare for GUI apps but harmless.
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted — exiting.\n")
