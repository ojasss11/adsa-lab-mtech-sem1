#!/usr/bin/env python3
"""
Right Single-Threaded Binary Search Tree (TBST) — Tkinter Visualizer
====================================================================

What this program does (in plain English):
    1. Stores numbers in a Binary Search Tree (left = smaller, right = larger).
    2. Adds RIGHT THREADS: when a node has no real right child, its right
       pointer "jumps" to the next node in sorted (inorder) order.
    3. Lets you Insert, run Inorder Traversal (via threads), Display the tree,
       and Exit — matching the classic practical menu operations.
    4. Draws the tree on a canvas:
         - Solid grey lines  = real left / right child edges
         - Red dashed lines  = right threads (to the inorder successor)
    5. Animates insert (nodes grow) and inorder traversal (highlights each
       visit and briefly flashes the thread link being followed).

How to run:
    python threaded_bst.py

Beginner tip — what is a "thread"?
    In a normal BST, empty right pointers are just None. In a RIGHT-THREADED
    BST we reuse that unused right pointer to point at the inorder successor
    (the next key you would print when listing keys in sorted order). A boolean
    flag ``is_right_thread`` tells us whether ``right`` is a real child or a
    thread. That is why we can walk the whole tree in sorted order WITHOUT
    recursion and WITHOUT an explicit stack.
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
from __future__ import annotations

import math
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Callable, Dict, List, Optional, Set, Tuple


# ===========================================================================
# PART 1 — The data structure: ThreadedNode + RightThreadedBST
# ===========================================================================
#
# Picture of ONE node in a Right Single-Threaded BST:
#
#                    ┌─────────────────────┐
#                    │  key = 50           │
#                    │  left ──────────────┼──► real left child  OR  None
#                    │  right ─────────────┼──► real right child OR thread
#                    │  is_right_thread    │    True  => right is a THREAD
#                    │                     │    False => right is a CHILD
#                    └─────────────────────┘
#
# We do NOT use left threads in this practical (Right Single-Threaded only).
# Left is either a real child node, or None.


class ThreadedNode:
    """One circle in the tree: a key, a left child link, and a right link.

    The right link is SPECIAL:
        - If ``is_right_thread`` is False → ``right`` is a normal right CHILD.
        - If ``is_right_thread`` is True  → ``right`` is a THREAD pointing to
          this node's inorder successor (or None if there is no successor).

    Beginner example after inserting 50, then 30, then 70:

            50
           /  \\
         30    70

        Node 30: no right child → right THREAD points to 50 (successor)
                 is_right_thread = True
        Node 50: has a real right child 70 → is_right_thread = False
        Node 70: no right child → right THREAD is None (largest key)
                 is_right_thread = True
    """

    __slots__ = ("key", "left", "right", "is_right_thread")

    def __init__(self, key: int) -> None:
        # The number stored in this node (example: 50).
        self.key: int = key

        # LEFT is always a normal child pointer (or None). No left threads here.
        self.left: Optional[ThreadedNode] = None

        # RIGHT may be a child OR a thread — check ``is_right_thread``.
        # For a brand-new node we start with "thread to nowhere" (None).
        self.right: Optional[ThreadedNode] = None

        # True  => self.right points to the inorder successor (a THREAD).
        # False => self.right points to a real right CHILD.
        self.is_right_thread: bool = True

    def __repr__(self) -> str:
        tag = "T" if self.is_right_thread else "C"
        right_key = self.right.key if self.right is not None else None
        return f"ThreadedNode({self.key}, right={right_key}/{tag})"


class RightThreadedBST:
    """Right Single-Threaded Binary Search Tree.

    Practical operations exposed to the GUI / menu:
        1. insert(key)            — add a key and keep threads correct
        2. inorder()              — sorted walk using threads (no recursion/stack)
        3. display_structure()    — text description of nodes + threads
        4. (Exit is handled by the GUI closing the window)

    Extra helpers used by the visualizer:
        search(key), clear(), height(), size, collect_edges(), etc.
    """

    def __init__(self) -> None:
        # Top of the tree. None means empty.
        self._root: Optional[ThreadedNode] = None
        self._size: int = 0

    # ------------------------------------------------------------------
    # Simple properties
    # ------------------------------------------------------------------

    @property
    def root(self) -> Optional[ThreadedNode]:
        return self._root

    @property
    def size(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._root is None

    def clear(self) -> None:
        """Wipe the whole tree (used by the visualizer reset path)."""
        self._root = None
        self._size = 0

    # ------------------------------------------------------------------
    # 1. INSERT — the heart of keeping threads correct
    # ------------------------------------------------------------------
    #
    # High-level idea (read this twice if you are new):
    #
    #   Walk down like a normal BST until you find where the new key belongs.
    #   BUT: when looking at a node's RIGHT side, stop if ``is_right_thread``
    #   is True — that right pointer is NOT a child, so you cannot descend.
    #
    #   Case A — insert as LEFT child of parent P:
    #       P.left = new_node
    #       new_node.right = P          # thread: successor of new_node is P
    #       new_node.is_right_thread = True
    #
    #   Case B — insert as RIGHT child of parent P:
    #       # P's old right was a thread to its successor S (or None).
    #       new_node.right = P.right    # inherit that successor thread
    #       new_node.is_right_thread = True
    #       P.right = new_node          # P now has a REAL right child
    #       P.is_right_thread = False
    #
    # Why Case A threads to P:
    #   In inorder (Left, Root, Right), after finishing the new left child
    #   we visit P next — so P IS the inorder successor of the new node.

    def insert(self, key: int) -> bool:
        """Insert ``key``. Return True if added, False if it was a duplicate."""
        # Empty tree: the first node is both root and a leaf with no successor.
        if self._root is None:
            self._root = ThreadedNode(key)
            # right=None, is_right_thread=True  → "thread to nowhere"
            self._size = 1
            return True

        parent: Optional[ThreadedNode] = None
        current: Optional[ThreadedNode] = self._root

        # --- Find the insertion parent (iterative BST walk) ---
        while current is not None:
            parent = current
            if key == current.key:
                return False  # duplicates not allowed
            if key < current.key:
                # Descend left only if a real left child exists.
                if current.left is None:
                    break
                current = current.left
            else:
                # key > current.key
                # IMPORTANT: if right is a THREAD, do NOT follow it as a child.
                if current.is_right_thread:
                    break
                current = current.right

        # Tree was non-empty so the descent loop above always assigns a valid parent.
        assert parent is not None  # tree was non-empty, so parent exists
        new_node = ThreadedNode(key)

        if key < parent.key:
            # ----- Case A: new node becomes LEFT child of parent -----
            parent.left = new_node
            # Inorder successor of the new left child is the parent itself.
            new_node.right = parent
            new_node.is_right_thread = True
        else:
            # ----- Case B: new node becomes RIGHT child of parent -----
            # Parent used to thread to its successor; the new node inherits it.
            new_node.right = parent.right
            new_node.is_right_thread = True
            parent.right = new_node
            parent.is_right_thread = False  # right is now a real CHILD

        self._size += 1
        return True

    # ------------------------------------------------------------------
    # 2. INORDER TRAVERSAL — using threads, no recursion, no stack
    # ------------------------------------------------------------------
    #
    # Algorithm (Morris-style walk that the threads make trivial):
    #
    #   Step 1: Start at the LEFTMOST node (smallest key).
    #   Step 2: Visit (print / collect) the current node.
    #   Step 3: Move to the next node in sorted order:
    #       - If ``is_right_thread`` is True  → follow the THREAD (easy jump).
    #       - Else                            → go to right child, then keep
    #                                           going LEFT until you cannot.
    #   Step 4: Repeat until current becomes None.
    #
    # This visits every node exactly once and produces sorted order.
    # Space: O(1) extra — we only keep a few pointers, never a call stack.

    def inorder(self) -> List[int]:
        """Return keys in sorted order by following right threads.

        Guarantees:
            - No recursion
            - No explicit stack / queue
            - Uses only the right-thread links maintained by insert()
        """
        result: List[int] = []
        if self._root is None:
            return result

        # Step 1 — leftmost node of the whole tree.
        current: Optional[ThreadedNode] = self._leftmost(self._root)

        while current is not None:
            # Step 2 — visit.
            result.append(current.key)

            # Step 3 — advance to inorder successor.
            if current.is_right_thread:
                # Follow the red dashed thread to the successor.
                current = current.right
            else:
                # Real right subtree exists: successor is its leftmost node.
                current = self._leftmost(current.right)

        return result

    def inorder_steps(self) -> List[Tuple[int, Optional[int], str]]:
        """Same walk as ``inorder``, but return animation-friendly steps.

        Each step is a tuple:
            (visited_key, next_key_or_None, how_we_will_leave)
        where ``how_we_will_leave`` is one of:
            "thread"  — next move follows a right THREAD
            "child"   — next move goes into a real right subtree (then leftmost)
            "done"    — this was the last node
        """
        steps: List[Tuple[int, Optional[int], str]] = []
        if self._root is None:
            return steps

        # Walk leftmost-first and classify each step's outgoing link for the GUI animator.
        current: Optional[ThreadedNode] = self._leftmost(self._root)
        while current is not None:
            if current.is_right_thread:
                nxt = current.right
                how = "done" if nxt is None else "thread"
                steps.append((current.key, nxt.key if nxt else None, how))
                current = nxt
            else:
                nxt = self._leftmost(current.right)
                steps.append((current.key, nxt.key if nxt else None, "child"))
                current = nxt
        return steps

    @staticmethod
    def _leftmost(node: Optional[ThreadedNode]) -> Optional[ThreadedNode]:
        """Walk left children until we cannot (smallest key in this subtree)."""
        if node is None:
            return None
        while node.left is not None:
            node = node.left
        return node

    # ------------------------------------------------------------------
    # 3. DISPLAY — text view of nodes + child edges + right threads
    # ------------------------------------------------------------------

    def display_structure(self) -> str:
        """Human-readable dump distinguishing children from right threads.

        Example line:
            30 | left=None | right=50 [THREAD → successor]
            50 | left=30   | right=70 [CHILD]
        """
        if self._root is None:
            return "(empty tree)"

        lines: List[str] = [
            "Right Single-Threaded BST - node map",
            "Solid CHILD links vs THREAD (inorder successor) links:",
            "",
        ]

        # Format one line per node, explicitly labeling right pointers as THREAD vs CHILD.
        def describe(node: ThreadedNode) -> None:
            left_txt = "None" if node.left is None else str(node.left.key)
            if node.is_right_thread:
                if node.right is None:
                    right_txt = "None [THREAD - no successor / largest key]"
                else:
                    right_txt = f"{node.right.key} [THREAD -> inorder successor]"
            else:
                right_txt = f"{node.right.key} [CHILD]" if node.right else "None [CHILD?]"
            lines.append(f"  {node.key:>4} | left={left_txt:<6} | right={right_txt}")

        # Walk real structure only (never follow threads as children).
        def walk(node: Optional[ThreadedNode]) -> None:
            if node is None:
                return
            describe(node)
            walk(node.left)
            if not node.is_right_thread:
                walk(node.right)

        walk(self._root)
        lines.append("")
        lines.append("Inorder (via threads): " + " -> ".join(map(str, self.inorder())))
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Helpers for search / height / edge collection (visualizer)
    # ------------------------------------------------------------------

    def search(self, key: int) -> bool:
        """Return True if ``key`` is in the tree (iterative; respects threads)."""
        # Stop immediately when right is a thread because no real right subtree exists.
        current = self._root
        while current is not None:
            if key == current.key:
                return True
            if key < current.key:
                current = current.left
            else:
                if current.is_right_thread:
                    return False
                current = current.right
        return False

    def height(self) -> int:
        """Longest root→leaf path length; empty tree = −1."""
        return self._height(self._root)

    def _height(self, node: Optional[ThreadedNode]) -> int:
        # Compute height over real child edges only (ignore right links flagged as threads).
        if node is None:
            return -1
        left_h = self._height(node.left)
        right_h = self._height(node.right if not node.is_right_thread else None)
        return 1 + max(left_h, right_h)

    def collect_child_edges(self) -> List[Tuple[int, int]]:
        """(parent, child) pairs for REAL left/right children only."""
        pairs: List[Tuple[int, int]] = []

        # Traverse real children only so threads are not treated as structural child edges.
        def walk(node: Optional[ThreadedNode]) -> None:
            if node is None:
                return
            if node.left is not None:
                pairs.append((node.key, node.left.key))
                walk(node.left)
            if not node.is_right_thread and node.right is not None:
                pairs.append((node.key, node.right.key))
                walk(node.right)

        walk(self._root)
        return pairs

    def collect_right_threads(self) -> List[Tuple[int, int]]:
        """(from_key, successor_key) pairs for right THREADS only."""
        threads: List[Tuple[int, int]] = []

        # Collect every non-null right pointer flagged as an inorder thread.
        def walk(node: Optional[ThreadedNode]) -> None:
            if node is None:
                return
            if node.is_right_thread and node.right is not None:
                threads.append((node.key, node.right.key))
            walk(node.left)
            if not node.is_right_thread:
                walk(node.right)

        walk(self._root)
        return threads

    def __repr__(self) -> str:
        return f"RightThreadedBST(size={self._size}, inorder={self.inorder()})"


# ===========================================================================
# PART 2 — Tkinter GUI visualizer
# ===========================================================================
#
# Menu / buttons (exact practical operations):
#   1. Insert
#   2. Inorder Traversal   (animated, follows threads step-by-step)
#   3. Display Tree        (text panel + redraw canvas)
#   4. Exit
#
# Canvas legend:
#   Solid grey line  = child edge
#   Red dashed line  = right thread (to inorder successor)


class TBSTVisualizerApp:
    """Main window: Right-Threaded BST canvas + practical control buttons."""

    # ---- Layout / size ----
    NODE_RADIUS = 24
    LEVEL_GAP = 78
    WINDOW_MIN_W = 980
    WINDOW_MIN_H = 700

    # ---- Palette (teal nodes; red threads stand out) ----
    BG = "#E8EEF1"
    CANVAS_BG = "#F4F7F8"
    CARD_BG = "#FFFFFF"
    TEXT_MUTED = "#5A6A72"
    NODE_BASE = "#1F6F63"
    NODE_MID = "#2A8F80"
    NODE_HIGHLIGHT = "#7BC4B5"
    NODE_SHADOW = "#0F3D37"
    NODE_OUTLINE = "#164F47"
    NODE_TEXT = "#FFFFFF"
    EDGE_COLOR = "#7A8B94"          # solid child edges
    THREAD_COLOR = "#C62828"        # red dashed right-threads
    VISIT_COLOR = "#E07A3D"         # inorder visit highlight
    ACCENT_INSERT = "#1F6F63"
    ACCENT_INORDER = "#C45C26"
    ACCENT_DISPLAY = "#455A64"
    ACCENT_EXIT = "#6D4C41"

    # ---- Animation timing ----
    FRAME_MS = 16
    MOVE_MS = 380
    FADE_IN_MS = 320
    TRAVERSE_PAUSE_MS = 650         # pause on each visited node
    THREAD_FLASH_MS = 420           # how long a followed thread stays bold

    def __init__(self, root: tk.Tk) -> None:
        self.window = root
        self.window.title("Right-Threaded BST Visualizer")
        self.window.minsize(self.WINDOW_MIN_W, self.WINDOW_MIN_H)
        self.window.configure(bg=self.BG)

        self.tree = RightThreadedBST()

        # Visual state: key → {x, y, r, shadow, base, mid, shine, text}
        self._nodes: Dict[int, Dict[str, object]] = {}
        # Child edges: (parent, child) → canvas line id
        self._edges: Dict[Tuple[int, int], int] = {}
        # Right threads: (from, to) → canvas line id
        self._threads: Dict[Tuple[int, int], int] = {}
        self._layout: Dict[int, Tuple[float, float]] = {}

        self._busy = False
        self._anim_job: Optional[str] = None
        self._traverse_job: Optional[str] = None
        self._empty_text_id: Optional[int] = None
        self._legend_ids: List[int] = []

        self._build_styles()
        self._build_header()
        self._build_controls()
        self._build_canvas()
        self._build_status_and_display()

        self._show_empty_message()
        self._draw_legend()
        self._set_status("Ready. Enter a key and choose Insert, or pick an operation.")
        self._refresh_inorder_label()

        self.key_entry.bind("<Return>", lambda _e: self.on_insert())

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_styles(self) -> None:
        # Configure clam theme and flat button color mappings for the 4 menu actions.
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Title.TLabel", font=("Segoe UI Semibold", 17), background=self.BG, foreground="#1A2B32")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), background=self.BG, foreground=self.TEXT_MUTED)
        style.configure("Panel.TFrame", background=self.BG)
        style.configure("Card.TFrame", background=self.CARD_BG)
        style.configure("Status.TLabel", font=("Segoe UI", 10), background=self.CARD_BG, foreground="#1F6F63")
        style.configure("Trav.TLabel", font=("Consolas", 10), background=self.CARD_BG, foreground="#243038")
        style.configure("Stats.TLabel", font=("Segoe UI", 10), background=self.BG, foreground=self.TEXT_MUTED)

        for name, color, active in (
            ("Insert.TButton", self.ACCENT_INSERT, "#2A8F80"),
            ("Inorder.TButton", self.ACCENT_INORDER, "#D9773A"),
            ("Display.TButton", self.ACCENT_DISPLAY, "#607D8B"),
            ("Exit.TButton", self.ACCENT_EXIT, "#8D6E63"),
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
        # Top header banner summarizing solid child edges vs dashed right threads.
        header = ttk.Frame(self.window, style="Panel.TFrame", padding=(20, 14, 20, 4))
        header.pack(fill=tk.X)
        ttk.Label(header, text="Right Single-Threaded BST Visualizer", style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(
            header,
            text="Solid lines = child edges  ·  Red dashed lines = right threads (inorder successors)  ·  No duplicates",
            style="Sub.TLabel",
        ).pack(anchor=tk.W, pady=(2, 0))

    def _build_controls(self) -> None:
        """Exact practical menu as buttons: Insert / Inorder / Display / Exit."""
        panel = ttk.Frame(self.window, style="Panel.TFrame", padding=(20, 12))
        panel.pack(fill=tk.X)

        ttk.Label(panel, text="Key", style="Sub.TLabel").pack(side=tk.LEFT, padx=(0, 8))
        self.key_var = tk.StringVar()
        self.key_entry = ttk.Entry(panel, textvariable=self.key_var, width=12, font=("Segoe UI", 11))
        self.key_entry.pack(side=tk.LEFT, padx=(0, 14))
        self.key_entry.focus_set()

        self.btn_insert = ttk.Button(panel, text="1. Insert", style="Insert.TButton", command=self.on_insert)
        self.btn_inorder = ttk.Button(
            panel, text="2. Inorder Traversal", style="Inorder.TButton", command=self.on_inorder
        )
        self.btn_display = ttk.Button(
            panel, text="3. Display Tree", style="Display.TButton", command=self.on_display
        )
        self.btn_exit = ttk.Button(panel, text="4. Exit", style="Exit.TButton", command=self.on_exit)

        for btn in (self.btn_insert, self.btn_inorder, self.btn_display, self.btn_exit):
            btn.pack(side=tk.LEFT, padx=4)

        self.stats_var = tk.StringVar(value="Nodes: 0  ·  Height: -1")
        ttk.Label(panel, textvariable=self.stats_var, style="Stats.TLabel").pack(side=tk.RIGHT)

    def _build_canvas(self) -> None:
        # Expanding canvas surface that renders nodes, solid child edges, and dashed thread arrows.
        frame = ttk.Frame(self.window, style="Panel.TFrame", padding=(20, 4, 20, 4))
        frame.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(frame, background=self.CANVAS_BG, highlightthickness=0, bd=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _build_status_and_display(self) -> None:
        """Bottom card: status, live inorder label, and a Display text panel."""
        card = ttk.Frame(self.window, style="Card.TFrame", padding=(18, 12, 18, 14))
        card.pack(fill=tk.X, padx=20, pady=(6, 16))

        self.status_var = tk.StringVar(value="")
        ttk.Label(card, textvariable=self.status_var, style="Status.TLabel").pack(anchor=tk.W)

        self.inorder_var = tk.StringVar(value="Inorder (threads): (empty)")
        ttk.Label(card, textvariable=self.inorder_var, style="Trav.TLabel").pack(anchor=tk.W, pady=(6, 0))

        ttk.Separator(card, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        ttk.Label(
            card,
            text="Display output (nodes + threads):",
            style="Status.TLabel",
        ).pack(anchor=tk.W)

        self.display_box = scrolledtext.ScrolledText(
            card,
            height=6,
            font=("Consolas", 9),
            background="#FAFCFC",
            foreground="#243038",
            relief=tk.FLAT,
            borderwidth=0,
            wrap=tk.WORD,
        )
        self.display_box.pack(fill=tk.X, pady=(4, 0))
        self.display_box.insert(tk.END, "(Click \"3. Display Tree\" to print the structure here.)")
        self.display_box.configure(state=tk.DISABLED)

    # ------------------------------------------------------------------
    # Busy / input helpers
    # ------------------------------------------------------------------

    def _action_buttons(self) -> Tuple[ttk.Button, ...]:
        return (self.btn_insert, self.btn_inorder, self.btn_display)

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        state = tk.DISABLED if busy else tk.NORMAL
        for btn in self._action_buttons():
            btn.configure(state=state)
        # Exit stays available so the user can always quit.

    def _read_key(self) -> Optional[int]:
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
        self.status_var.set(f"Status: {message}")

    def _refresh_inorder_label(self) -> None:
        if self.tree.is_empty():
            self.inorder_var.set("Inorder (threads): (empty)")
        else:
            self.inorder_var.set("Inorder (threads): " + " → ".join(map(str, self.tree.inorder())))
        self.stats_var.set(f"Nodes: {self.tree.size}  ·  Height: {self.tree.height()}")

    def _clear_entry_focus(self) -> None:
        self.key_var.set("")
        self.key_entry.focus_set()

    def _write_display(self, text: str) -> None:
        # Temporarily unlock ScrolledText to replace its content, then restore read-only state.
        self.display_box.configure(state=tk.NORMAL)
        self.display_box.delete("1.0", tk.END)
        self.display_box.insert(tk.END, text)
        self.display_box.configure(state=tk.DISABLED)

    # ------------------------------------------------------------------
    # Button handlers — practical operations 1–4
    # ------------------------------------------------------------------

    def on_insert(self) -> None:
        """1. Insert — mutate TBST, then grow the new node on the canvas."""
        if self._busy:
            return

        key = self._read_key()
        if key is None:
            return

        # Snapshot existing node positions before recomputing the updated tree layout.
        old_pos = {k: (float(v["x"]), float(v["y"])) for k, v in self._nodes.items()}

        inserted = self.tree.insert(key)
        if not inserted:
            self._set_status(f"Node {key} already exists — duplicates are not allowed.")
            self.key_entry.focus_set()
            return

        self._hide_empty_message()
        self._set_status(f"Inserted {key}. Right threads updated.")
        self._clear_entry_focus()
        self._refresh_inorder_label()

        new_layout = self._compute_layout()

        # Keep survivors where they currently are; create the new node tiny.
        for k, (ox, oy) in old_pos.items():
            if k in self._nodes:
                self._nodes[k]["x"] = ox
                self._nodes[k]["y"] = oy
                self._place_node(k)

        if key in new_layout:
            tx, ty = new_layout[key]
            self._create_node_visual(key, tx, ty, 0.01)

        self._rebuild_edges_and_threads()
        self._run_transition(new_layout, grow_keys={key}, on_done=None)

    def on_inorder(self) -> None:
        """2. Inorder Traversal — animate visits following right threads."""
        if self._busy:
            return

        if self.tree.is_empty():
            self._set_status("Tree is empty — nothing to traverse.")
            return

        steps = self.tree.inorder_steps()
        if not steps:
            return

        self._cancel_traverse()
        self._set_busy(True)
        self._set_status("Inorder traversal started (following right threads)…")
        self._animate_inorder(steps, 0, [])

    def on_display(self) -> None:
        """3. Display Tree — text dump + ensure canvas edges/threads are drawn."""
        if self._busy:
            return

        text = self.tree.display_structure()
        self._write_display(text)
        self._rebuild_edges_and_threads()
        self._draw_legend()
        if self.tree.is_empty():
            self._set_status("Displayed empty tree.")
        else:
            self._set_status("Displayed tree structure (children vs right threads).")
        self._refresh_inorder_label()

    def on_exit(self) -> None:
        """4. Exit — close the window."""
        if self._busy:
            # Soft confirm if an animation is mid-flight.
            if not messagebox.askyesno("Exit", "An animation is running. Exit anyway?"):
                return
        self._cancel_anim_job()
        self._cancel_traverse()
        self.window.destroy()

    # ------------------------------------------------------------------
    # Inorder animation — highlight node, then flash the thread used
    # ------------------------------------------------------------------

    def _cancel_traverse(self) -> None:
        if self._traverse_job is not None:
            try:
                self.window.after_cancel(self._traverse_job)
            except tk.TclError:
                pass
            self._traverse_job = None
        # Restore any tinted nodes / bold threads.
        for key in list(self._nodes.keys()):
            self._restore_node_style(key)
        for pair, eid in self._threads.items():
            self.canvas.itemconfigure(eid, width=2, dash=(6, 4))

    def _animate_inorder(
        self,
        steps: List[Tuple[int, Optional[int], str]],
        index: int,
        visited: List[int],
    ) -> None:
        """Visit one node per step; if the link out is a thread, flash it red."""
        # Base case: all inorder steps visited; restore styles and unlock UI controls.
        if index >= len(steps):
            arrow = " → ".join(map(str, visited))
            self._set_status(f"Inorder complete: {arrow}")
            self.inorder_var.set("Inorder (threads): " + arrow)
            self._cancel_traverse()
            self._set_busy(False)
            return

        key, nxt, how = steps[index]
        visited.append(key)

        # Tint the visited node so the eye can follow the walk.
        for k in self._nodes:
            self._restore_node_style(k)
        self._tint_node(key, self.VISIT_COLOR)

        path_so_far = " → ".join(map(str, visited))
        if how == "thread" and nxt is not None:
            self._set_status(f"Visit {key}  →  follow THREAD to {nxt}    [{path_so_far}]")
            self._flash_thread(key, nxt)
        elif how == "child" and nxt is not None:
            self._set_status(f"Visit {key}  →  go to right subtree, then leftmost ({nxt})    [{path_so_far}]")
        else:
            self._set_status(f"Visit {key}  →  done    [{path_so_far}]")

        self.inorder_var.set("Inorder (threads): " + path_so_far + " …")

        def next_step() -> None:
            self._traverse_job = None
            self._animate_inorder(steps, index + 1, visited)

        self._traverse_job = self.window.after(self.TRAVERSE_PAUSE_MS, next_step)

    def _flash_thread(self, frm: int, to: int) -> None:
        """Temporarily thicken the red dashed thread being followed."""
        eid = self._threads.get((frm, to))
        if eid is None:
            return
        self.canvas.itemconfigure(eid, width=4, dash=(8, 3))
        self.canvas.tag_raise("thread")

        # Clear highlight/width after THREAD_FLASH_MS so only the active transition stands out.
        def restore() -> None:
            if (frm, to) in self._threads:
                self.canvas.itemconfigure(self._threads[(frm, to)], width=2, dash=(6, 4))

        # Fire-and-forget restore; traverse schedule is independent.
        self.window.after(self.THREAD_FLASH_MS, restore)

    # ------------------------------------------------------------------
    # Layout math (only follows REAL children, never threads)
    # ------------------------------------------------------------------

    def _compute_layout(self) -> Dict[int, Tuple[float, float]]:
        layout: Dict[int, Tuple[float, float]] = {}
        if self.tree.is_empty():
            return layout
        # Anchor root near top-center and halve horizontal spread at each tree level.
        width = max(self.canvas.winfo_width(), 1)
        root = self.tree.root
        assert root is not None
        self._fill_layout(root, width / 2, 52, max(width / 4, 70), layout)
        return layout

    def _fill_layout(
        self,
        node: Optional[ThreadedNode],
        x: float,
        y: float,
        offset: float,
        layout: Dict[int, Tuple[float, float]],
    ) -> None:
        if node is None:
            return
        layout[node.key] = (x, y)
        child_y = y + self.LEVEL_GAP
        child_offset = max(offset / 2, 32)
        if node.left is not None:
            self._fill_layout(node.left, x - offset, child_y, child_offset, layout)
        # Only descend into a real right CHILD — never into a thread.
        if not node.is_right_thread and node.right is not None:
            self._fill_layout(node.right, x + offset, child_y, child_offset, layout)

    def _on_canvas_resize(self, _event: tk.Event) -> None:
        self._draw_legend()
        if self.tree.is_empty():
            self._show_empty_message()
            return
        if self._busy:
            self._layout = self._compute_layout()
            return
        self._layout = self._compute_layout()
        for key, (x, y) in self._layout.items():
            if key in self._nodes:
                self._nodes[key]["x"] = x
                self._nodes[key]["y"] = y
                self._nodes[key]["r"] = float(self.NODE_RADIUS)
                self._place_node(key)
        self._rebuild_edges_and_threads()

    # ------------------------------------------------------------------
    # Canvas visuals
    # ------------------------------------------------------------------

    def _draw_legend(self) -> None:
        for item_id in self._legend_ids:
            self.canvas.delete(item_id)
        self._legend_ids.clear()

        x0, y0 = 16, 14
        # Child edge sample
        a = self.canvas.create_line(x0, y0, x0 + 36, y0, fill=self.EDGE_COLOR, width=3)
        b = self.canvas.create_text(
            x0 + 44, y0, text="Child edge (solid)", anchor=tk.W,
            fill=self.TEXT_MUTED, font=("Segoe UI", 9),
        )
        # Thread sample
        c = self.canvas.create_line(
            x0, y0 + 18, x0 + 36, y0 + 18,
            fill=self.THREAD_COLOR, width=2, dash=(6, 4),
        )
        d = self.canvas.create_text(
            x0 + 44, y0 + 18, text="Right thread (dashed)", anchor=tk.W,
            fill=self.THREAD_COLOR, font=("Segoe UI", 9),
        )
        self._legend_ids.extend([a, b, c, d])

    def _show_empty_message(self) -> None:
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
        # Build layered ovals (shadow, base, mid, shine) + centered key label on the canvas.
        r = max(radius, 0.01)
        shadow = self.canvas.create_oval(
            x - r + 2, y - r + 3, x + r + 2, y + r + 3,
            fill=self.NODE_SHADOW, outline="", width=0, tags=("node", f"n{key}"),
        )
        base = self.canvas.create_oval(
            x - r, y - r, x + r, y + r,
            fill=self.NODE_BASE, outline=self.NODE_OUTLINE, width=2,
            tags=("node", f"n{key}"),
        )
        mid_r = r * 0.78
        mid = self.canvas.create_oval(
            x - mid_r, y - mid_r, x + mid_r, y + mid_r,
            fill=self.NODE_MID, outline="", width=0, tags=("node", f"n{key}"),
        )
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
        if radius < 4:
            self.canvas.itemconfigure(text, state=tk.HIDDEN)

    def _destroy_node_visual(self, key: int) -> None:
        visual = self._nodes.pop(key, None)
        if visual is None:
            return
        for part in ("shadow", "base", "mid", "shine", "text"):
            self.canvas.delete(visual[part])

    def _clear_all_visuals(self) -> None:
        for key in list(self._nodes.keys()):
            self._destroy_node_visual(key)
        for eid in self._edges.values():
            self.canvas.delete(eid)
        self._edges.clear()
        for tid in self._threads.values():
            self.canvas.delete(tid)
        self._threads.clear()
        self._layout.clear()

    def _place_node(self, key: int) -> None:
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
        self.canvas.itemconfigure(v["text"], state=tk.NORMAL if r >= 4 else tk.HIDDEN)

    def _tint_node(self, key: int, color: str) -> None:
        v = self._nodes.get(key)
        if v is None:
            return
        self.canvas.itemconfigure(v["base"], fill=color, outline=color)
        self.canvas.itemconfigure(v["mid"], fill=color)
        self.canvas.itemconfigure(v["shine"], fill=color)

    def _restore_node_style(self, key: int) -> None:
        v = self._nodes.get(key)
        if v is None:
            return
        self.canvas.itemconfigure(v["base"], fill=self.NODE_BASE, outline=self.NODE_OUTLINE)
        self.canvas.itemconfigure(v["mid"], fill=self.NODE_MID)
        self.canvas.itemconfigure(v["shine"], fill=self.NODE_HIGHLIGHT)

    def _endpoint(
        self, x1: float, y1: float, x2: float, y2: float, radius: float
    ) -> Tuple[float, float, float, float]:
        """Shorten a line so it stops at the circle borders (prettier arrows)."""
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        return (
            x1 + ux * radius,
            y1 + uy * radius,
            x2 - ux * radius,
            y2 - uy * radius,
        )

    def _rebuild_edges_and_threads(self) -> None:
        """Draw solid child edges and red dashed right-threads."""
        needed_edges = set(self.tree.collect_child_edges())
        needed_threads = set(self.tree.collect_right_threads())

        # Remove obsolete child edges.
        for pair in list(self._edges.keys()):
            if pair not in needed_edges:
                self.canvas.delete(self._edges.pop(pair))

        # Remove obsolete threads.
        for pair in list(self._threads.keys()):
            if pair not in needed_threads:
                self.canvas.delete(self._threads.pop(pair))

        r = float(self.NODE_RADIUS)

        # Draw solid grey lines for real parent-child links.
        for parent, child in needed_edges:
            if parent not in self._nodes or child not in self._nodes:
                continue
            x1, y1 = float(self._nodes[parent]["x"]), float(self._nodes[parent]["y"])
            x2, y2 = float(self._nodes[child]["x"]), float(self._nodes[child]["y"])
            a, b, c, d = self._endpoint(x1, y1, x2, y2, r)
            if (parent, child) in self._edges:
                self.canvas.coords(self._edges[(parent, child)], a, b, c, d)
            else:
                eid = self.canvas.create_line(
                    a, b, c, d,
                    fill=self.EDGE_COLOR, width=3,
                    capstyle=tk.ROUND, joinstyle=tk.ROUND,
                    tags=("edge",),
                )
                self._edges[(parent, child)] = eid

        # Draw red dashed arrows for right threads pointing to inorder successors.
        for frm, to in needed_threads:
            if frm not in self._nodes or to not in self._nodes:
                continue
            x1, y1 = float(self._nodes[frm]["x"]), float(self._nodes[frm]["y"])
            x2, y2 = float(self._nodes[to]["x"]), float(self._nodes[to]["y"])
            a, b, c, d = self._endpoint(x1, y1, x2, y2, r)
            if (frm, to) in self._threads:
                self.canvas.coords(self._threads[(frm, to)], a, b, c, d)
            else:
                # smooth=True + dash gives a readable curved-looking thread
                # without overlapping solid edges as much; still a straight dash.
                tid = self.canvas.create_line(
                    a, b, c, d,
                    fill=self.THREAD_COLOR, width=2, dash=(6, 4),
                    arrow=tk.LAST, arrowshape=(10, 12, 4),
                    tags=("thread",),
                )
                self._threads[(frm, to)] = tid

        # Stacking order (safe even when a tag has no items yet):
        # raise thread, then node — so nodes sit above threads and edges.
        # Do NOT use tag_raise("thread", "edge"): Tk errors if "edge" is empty
        # (e.g. first insert has a root only, no child edges yet).
        self.canvas.tag_raise("thread")
        self.canvas.tag_raise("node")
        self._draw_legend()

    def _sync_link_coords(self) -> None:
        """Update edge/thread endpoints each animation frame."""
        r = float(self.NODE_RADIUS)
        for (parent, child), eid in self._edges.items():
            if parent not in self._nodes or child not in self._nodes:
                continue
            x1, y1 = float(self._nodes[parent]["x"]), float(self._nodes[parent]["y"])
            x2, y2 = float(self._nodes[child]["x"]), float(self._nodes[child]["y"])
            a, b, c, d = self._endpoint(x1, y1, x2, y2, r)
            self.canvas.coords(eid, a, b, c, d)
        for (frm, to), tid in self._threads.items():
            if frm not in self._nodes or to not in self._nodes:
                continue
            x1, y1 = float(self._nodes[frm]["x"]), float(self._nodes[frm]["y"])
            x2, y2 = float(self._nodes[to]["x"]), float(self._nodes[to]["y"])
            a, b, c, d = self._endpoint(x1, y1, x2, y2, r)
            self.canvas.coords(tid, a, b, c, d)

    # ------------------------------------------------------------------
    # Animation engine — non-blocking after() loop
    # ------------------------------------------------------------------

    @staticmethod
    def _ease(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def _cancel_anim_job(self) -> None:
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
        on_done: Optional[Callable[[], None]],
    ) -> None:
        """Slide existing nodes and grow newly inserted keys (non-blocking)."""
        self._cancel_anim_job()
        self._set_busy(True)
        self._layout = dict(targets)

        starts: Dict[int, Tuple[float, float, float]] = {}
        ends: Dict[int, Tuple[float, float, float]] = {}

        for key, visual in self._nodes.items():
            sx, sy, sr = float(visual["x"]), float(visual["y"]), float(visual["r"])
            starts[key] = (sx, sy, sr)
            tx, ty = targets.get(key, (sx, sy))
            if key in grow_keys:
                ends[key] = (tx, ty, float(self.NODE_RADIUS))
            else:
                ends[key] = (tx, ty, float(self.NODE_RADIUS))

        duration = self.MOVE_MS
        if grow_keys:
            duration = max(duration, self.FADE_IN_MS)

        started = [None]

        # Interpolate node coordinates and radii over FRAME_MS ticks without blocking mainloop().
        def frame() -> None:
            now = self.window.tk.call("clock", "milliseconds")
            if started[0] is None:
                started[0] = int(now)
            elapsed = int(now) - int(started[0])
            t = self._ease(elapsed / duration if duration else 1.0)

            for key in list(self._nodes.keys()):
                if key not in starts or key not in ends:
                    continue
                sx, sy, sr = starts[key]
                ex, ey, er = ends[key]
                self._nodes[key]["x"] = sx + (ex - sx) * t
                self._nodes[key]["y"] = sy + (ey - sy) * t
                self._nodes[key]["r"] = sr + (er - sr) * t
                self._place_node(key)

            self._sync_link_coords()

            if elapsed < duration:
                self._anim_job = self.window.after(self.FRAME_MS, frame)
            else:
                self._anim_job = None
                for key in list(self._nodes.keys()):
                    if key in ends:
                        ex, ey, er = ends[key]
                        self._nodes[key]["x"] = ex
                        self._nodes[key]["y"] = ey
                        self._nodes[key]["r"] = er
                        self._place_node(key)
                        self._restore_node_style(key)
                self._sync_link_coords()
                if on_done is not None:
                    on_done()
                else:
                    self._set_busy(False)

        frame()


# ===========================================================================
# PART 3 — Program entry point
# ===========================================================================

def main() -> None:
    """Create the Tk window, attach the TBST visualizer, and start mainloop."""
    root = tk.Tk()
    TBSTVisualizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted — exiting.\n")
