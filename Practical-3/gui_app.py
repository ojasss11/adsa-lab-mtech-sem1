"""
Self-Balancing Tree Visualizer - Practical 3 GUI.

A production-grade Tkinter desktop application that interactively renders
AVL Trees and Red-Black Trees.  Imports the algorithmic cores from
``avl_tree`` and ``red_black_tree`` without modifying them, keeping the
visualizer a pure presentation / control layer.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, List, Optional, Tuple, Union

from avl_tree import AVLNode, AVLTree
from red_black_tree import BLACK, RED, RBNode, RedBlackTree

# ---------------------------------------------------------------------------
# Layout / drawing constants
# ---------------------------------------------------------------------------

# Geometric spacing and colour palette constants for AVL vs Red-Black rendering.
NODE_RADIUS: int = 22
LEVEL_GAP: int = 80
H_PADDING: int = 40
V_PADDING: int = 40

AVL_FILL: str = "#2B6CB0"
AVL_OUTLINE: str = "#1A365D"
RB_RED_FILL: str = "#C53030"
RB_BLACK_FILL: str = "#1A202C"
RB_OUTLINE: str = "#000000"
EDGE_COLOR: str = "#4A5568"
TEXT_COLOR: str = "#FFFFFF"
LABEL_COLOR: str = "#2D3748"
CANVAS_BG: str = "#EDF2F7"

TreeBackend = Union[AVLTree, RedBlackTree]


class TreeVisualizerApp:
    """Interactive multi-panel visualizer for AVL and Red-Black Trees.

    Layout
    ------
    * **Toolbar** (top) - key entry, Insert, Clear/Reset, mode selector.
    * **Canvas** (centre) - dynamic tree graph with coloured nodes and edges.
    * **Metrics log** (bottom) - live rotation / recolour / height / traversal
      statistics after every mutation.
    """

    def __init__(self, root: tk.Tk, initial_mode: str = "AVL") -> None:
        # Normalize mode selector string and configure main window geometry.
        self.root = root
        mode = "RBT" if initial_mode.upper() in {"RBT", "RED-BLACK", "REDBLACK"} else "AVL"
        title_mode = "AVL" if mode == "AVL" else "Red-Black"
        self.root.title(f"Self-Balancing Tree Visualizer - Practical 3 ({title_mode})")
        self.root.minsize(960, 640)
        self.root.geometry("1100x720")

        # Initialize Tk control variables and active tree backend instance.
        self.mode: tk.StringVar = tk.StringVar(value=mode)
        self.key_var: tk.StringVar = tk.StringVar()
        self.tree: TreeBackend = AVLTree() if mode == "AVL" else RedBlackTree()

        self._build_layout()
        self._bind_events()
        self._log(f"Ready. Mode: {self._mode_label()}. Insert integer keys.")
        self._redraw()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        """Assemble toolbar, canvas, and metrics panels."""
        # Expand central canvas row (row 1) on resize while keeping toolbar/metrics fixed.
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        self.root.rowconfigure(2, weight=0)

        self._build_toolbar()
        self._build_canvas_panel()
        self._build_metrics_panel()

    def _build_toolbar(self) -> None:
        """Create the top control toolbar."""
        toolbar = ttk.Frame(self.root, padding=(12, 10))
        toolbar.grid(row=0, column=0, sticky="ew")
        toolbar.columnconfigure(7, weight=1)

        # Key input box + Insert and Clear action buttons.
        ttk.Label(toolbar, text="Key:").grid(row=0, column=0, padx=(0, 4))

        self.entry = ttk.Entry(toolbar, textvariable=self.key_var, width=12)
        self.entry.grid(row=0, column=1, padx=(0, 8))
        self.entry.focus_set()

        self.insert_btn = ttk.Button(
            toolbar,
            text="Insert Key",
            command=self._on_insert,
        )
        self.insert_btn.grid(row=0, column=2, padx=(0, 8))

        self.clear_btn = ttk.Button(
            toolbar,
            text="Clear / Reset",
            command=self._on_clear,
        )
        self.clear_btn.grid(row=0, column=3, padx=(0, 16))

        ttk.Separator(toolbar, orient="vertical").grid(
            row=0, column=4, sticky="ns", padx=(0, 16)
        )

        # Backend mode radio buttons (AVL vs Red-Black) and live mode badge.
        ttk.Label(toolbar, text="Mode:").grid(row=0, column=5, padx=(0, 4))

        mode_frame = ttk.Frame(toolbar)
        mode_frame.grid(row=0, column=6, sticky="w")

        ttk.Radiobutton(
            mode_frame,
            text="AVL Tree",
            variable=self.mode,
            value="AVL",
            command=self._on_mode_change,
        ).pack(side="left", padx=(0, 8))

        ttk.Radiobutton(
            mode_frame,
            text="Red-Black Tree",
            variable=self.mode,
            value="RBT",
            command=self._on_mode_change,
        ).pack(side="left")

        self.mode_badge = ttk.Label(
            toolbar,
            text=f"Mode: {self._mode_label()}",
            font=("Segoe UI", 10, "bold"),
        )
        self.mode_badge.grid(row=0, column=7, sticky="e")

    def _build_canvas_panel(self) -> None:
        """Create the central scrollable canvas for tree rendering."""
        # Scrollable Tkinter canvas framed with horizontal and vertical scrollbars.
        canvas_frame = ttk.Frame(self.root, padding=(12, 0))
        canvas_frame.grid(row=1, column=0, sticky="nsew")
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            canvas_frame,
            background=CANVAS_BG,
            highlightthickness=1,
            highlightbackground="#CBD5E0",
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")

        y_scroll = ttk.Scrollbar(
            canvas_frame,
            orient="vertical",
            command=self.canvas.yview,
        )
        y_scroll.grid(row=0, column=1, sticky="ns")

        x_scroll = ttk.Scrollbar(
            canvas_frame,
            orient="horizontal",
            command=self.canvas.xview,
        )
        x_scroll.grid(row=1, column=0, sticky="ew")

        self.canvas.configure(
            yscrollcommand=y_scroll.set,
            xscrollcommand=x_scroll.set,
        )

    def _build_metrics_panel(self) -> None:
        """Create the bottom real-time metrics / status log."""
        # Metrics summary banner above a read-only scrolled operation log.
        metrics_frame = ttk.LabelFrame(
            self.root,
            text="Metrics Log",
            padding=(10, 6),
        )
        metrics_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(8, 12))
        metrics_frame.columnconfigure(0, weight=1)

        self.metrics_summary = ttk.Label(
            metrics_frame,
            text="Rotations: 0  |  Recolors: 0  |  Height: 0  |  Root: -",
            font=("Consolas", 10),
            anchor="w",
        )
        self.metrics_summary.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        log_container = ttk.Frame(metrics_frame)
        log_container.grid(row=1, column=0, sticky="ew")
        log_container.columnconfigure(0, weight=1)

        self.log_text = tk.Text(
            log_container,
            height=6,
            wrap="word",
            font=("Consolas", 9),
            state="disabled",
            background="#F7FAFC",
            relief="flat",
            borderwidth=1,
        )
        self.log_text.grid(row=0, column=0, sticky="ew")

        log_scroll = ttk.Scrollbar(
            log_container,
            orient="vertical",
            command=self.log_text.yview,
        )
        log_scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.configure(yscrollcommand=log_scroll.set)

    def _bind_events(self) -> None:
        """Wire keyboard shortcuts and resize redraws."""
        # Bind Enter for quick insertion, Ctrl+R for reset, and <Configure> for re-centring.
        self.root.bind("<Return>", lambda _event: self._on_insert())
        self.root.bind("<Control-r>", lambda _event: self._on_clear())
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_insert(self) -> None:
        """Validate input, insert into the active tree, and refresh UI."""
        # Validate integer key input before mutating the active tree backend.
        raw: str = self.key_var.get().strip()
        if not raw:
            messagebox.showwarning("Input Required", "Please enter an integer key.")
            return

        try:
            key: int = int(raw)
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                f"'{raw}' is not a valid integer. Enter a whole number.",
            )
            self.key_var.set("")
            return

        # Snapshot rotation/recolor counters to report exact per-insertion deltas.
        before_rotations: int = self.tree.rotation_count
        before_recolors: int = getattr(self.tree, "recolor_count", 0)

        self.tree.insert(key)

        after_rotations: int = self.tree.rotation_count
        after_recolors: int = getattr(self.tree, "recolor_count", 0)
        delta_rot: int = after_rotations - before_rotations
        delta_rec: int = after_recolors - before_recolors

        self.key_var.set("")
        self.entry.focus_set()

        detail_parts: List[str] = [f"Inserted {key}"]
        if delta_rot:
            detail_parts.append(f"+{delta_rot} rotation(s)")
        if delta_rec:
            detail_parts.append(f"+{delta_rec} recolor(s)")
        if delta_rot == 0 and delta_rec == 0:
            detail_parts.append("no structural change (duplicate or trivial)")

        # Refresh summary strip, append log entry, and redraw updated tree geometry.
        self._update_metrics()
        self._log(" | ".join(detail_parts) + " || " + self.metrics_summary.cget("text"))
        self._redraw()

    def _on_clear(self) -> None:
        """Reset the active tree backend and clear the canvas / log."""
        self._reset_tree()
        # Wipe canvas and log before re-initializing empty placeholder.
        self.canvas.delete("all")
        self._clear_log()
        self._log(f"Tree reset. Mode: {self._mode_label()}.")
        self._update_metrics()
        self._redraw()

    def _on_mode_change(self) -> None:
        """Switch between AVL and Red-Black backends, resetting state."""
        self._reset_tree()
        self.mode_badge.configure(text=f"Mode: {self._mode_label()}")
        # Wipe canvas and log when switching between AVL and Red-Black backends.
        self.canvas.delete("all")
        self._clear_log()
        self._log(f"Switched to {self._mode_label()} mode. Tree cleared.")
        self._update_metrics()
        self._redraw()

    def _on_canvas_resize(self, _event: tk.Event) -> None:  # type: ignore[type-arg]
        """Redraw when the canvas is resized so the tree stays centred."""
        self._redraw()

    # ------------------------------------------------------------------
    # Tree backend helpers
    # ------------------------------------------------------------------

    def _mode_label(self) -> str:
        return "AVL Tree" if self.mode.get() == "AVL" else "Red-Black Tree"

    def _reset_tree(self) -> None:
        """Instantiate a fresh backend matching the selected mode."""
        if self.mode.get() == "AVL":
            self.tree = AVLTree()
        else:
            self.tree = RedBlackTree()

    def _is_empty(self) -> bool:
        # AVL uses None for empty root; Red-Black uses the shared NIL sentinel.
        if isinstance(self.tree, AVLTree):
            return self.tree.root is None
        return self.tree._is_nil(self.tree.root)

    # ------------------------------------------------------------------
    # Metrics / logging
    # ------------------------------------------------------------------

    def _log(self, message: str) -> None:
        """Append a line to the scrolling metrics log."""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"> {message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _clear_log(self) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _update_metrics(self) -> None:
        """Refresh the summary strip from the live tree state."""
        rotations: int = self.tree.rotation_count
        recolors: int = getattr(self.tree, "recolor_count", 0)

        if self._is_empty():
            summary = (
                f"Rotations: {rotations}  |  Recolors: {recolors}  |  "
                f"Height: 0  |  Root: (empty)  |  In-order: []"
            )
            self.metrics_summary.configure(text=summary)
            return

        # Extract tree-specific metrics: AVL balance factor vs RBT black-height & colours.
        if isinstance(self.tree, AVLTree):
            assert self.tree.root is not None
            height: int = self.tree._height(self.tree.root)
            bf: int = self.tree._balance_factor(self.tree.root)
            root_status: str = f"{self.tree.root.key} (bf={bf})"
            black_h: str = "n/a"
            traversal: str = str(self.tree.inorder())
        else:
            height = self._rb_structural_height(self.tree.root)
            black_h_val: int = self.tree.black_height()
            black_h = str(black_h_val)
            root_status = f"{self.tree.root.key} [{self.tree.root.color}]"
            pairs = self.tree.inorder()
            traversal = str([(k, c) for k, c in pairs])

        summary = (
            f"Rotations: {rotations}  |  Recolors: {recolors}  |  "
            f"Height: {height}  |  Black-height: {black_h}  |  "
            f"Root: {root_status}  |  In-order: {traversal}"
        )
        self.metrics_summary.configure(text=summary)

    def _rb_structural_height(self, node: RBNode) -> int:
        """Compute ordinary tree height for a Red-Black node (NIL = 0)."""
        assert isinstance(self.tree, RedBlackTree)
        if self.tree._is_nil(node):
            return 0
        left = node.left if node.left is not None else self.tree.NIL
        right = node.right if node.right is not None else self.tree.NIL
        return 1 + max(
            self._rb_structural_height(left),
            self._rb_structural_height(right),
        )

    # ------------------------------------------------------------------
    # Canvas rendering engine
    # ------------------------------------------------------------------

    def _redraw(self) -> None:
        """Clear the canvas and redraw the current tree."""
        # Clear previous items and show empty-state hint when tree has no nodes.
        self.canvas.delete("all")

        if self._is_empty():
            self._draw_placeholder()
            return

        positions = self._compute_positions()
        if not positions:
            self._draw_placeholder()
            return

        # Draw parent-child edges first so node ovals render cleanly on top.
        self._draw_edges(positions)
        self._draw_nodes(positions)
        self._update_scroll_region(positions)

    def _draw_placeholder(self) -> None:
        """Show a centred hint when the tree is empty."""
        width: int = max(self.canvas.winfo_width(), 200)
        height: int = max(self.canvas.winfo_height(), 200)
        self.canvas.create_text(
            width // 2,
            height // 2,
            text=f"Empty {self._mode_label()}\nInsert a key to begin",
            fill="#718096",
            font=("Segoe UI", 14),
            justify="center",
        )

    def _compute_positions(self) -> List[Tuple[Any, float, float]]:
        """Assign canvas (x, y) coordinates to every non-empty node.

        Uses an in-order index for horizontal placement so sibling subtrees
        never overlap, and depth for vertical placement.
        """
        # Step 1: collect nodes in-order to assign non-overlapping horizontal slots.
        nodes_inorder: List[Any] = []
        self._collect_inorder_nodes(self._get_root(), nodes_inorder)

        if not nodes_inorder:
            return []

        canvas_width: int = max(self.canvas.winfo_width(), 400)
        n: int = len(nodes_inorder)
        usable_width: float = max(canvas_width - 2 * H_PADDING, n * NODE_RADIUS * 3)
        slot: float = usable_width / max(n, 1)

        index_map = {id(node): idx for idx, node in enumerate(nodes_inorder)}
        positions: List[Tuple[Any, float, float]] = []

        # Step 2: map each node's in-order index to X and recursion depth to Y.
        def walk(node: Any, depth: int) -> None:
            if self._node_is_empty(node):
                return
            idx: int = index_map[id(node)]
            x: float = H_PADDING + slot * (idx + 0.5)
            y: float = V_PADDING + depth * LEVEL_GAP + NODE_RADIUS
            positions.append((node, x, y))
            walk(self._left_of(node), depth + 1)
            walk(self._right_of(node), depth + 1)

        walk(self._get_root(), 0)

        # Centre the layout if the canvas is wider than the computed span.
        if positions:
            min_x = min(p[1] for p in positions)
            max_x = max(p[1] for p in positions)
            span = max_x - min_x
            offset = (canvas_width - span) / 2 - min_x if span < canvas_width else 0
            if offset:
                positions = [(n, x + offset, y) for n, x, y in positions]

        return positions

    def _draw_edges(self, positions: List[Tuple[Any, float, float]]) -> None:
        """Draw parent-to-child line segments beneath the node circles."""
        # Draw line segments connecting every node to its non-empty left/right children.
        pos_map = {id(node): (x, y) for node, x, y in positions}

        # Connect each node to its non-empty left and right children.
        for node, x, y in positions:
            for child in (self._left_of(node), self._right_of(node)):
                if self._node_is_empty(child):
                    continue
                child_pos = pos_map.get(id(child))
                if child_pos is None:
                    continue
                cx, cy = child_pos
                self.canvas.create_line(
                    x, y, cx, cy,
                    fill=EDGE_COLOR,
                    width=2,
                    tags=("edge",),
                )

    def _draw_nodes(self, positions: List[Tuple[Any, float, float]]) -> None:
        """Draw filled node circles with key labels and annotations."""
        # Render each node's circle, key text, and metadata annotation (h/bf or RED/BLACK).
        for node, x, y in positions:
            fill, outline, label, annotation = self._node_style(node)
            self.canvas.create_oval(
                x - NODE_RADIUS,
                y - NODE_RADIUS,
                x + NODE_RADIUS,
                y + NODE_RADIUS,
                fill=fill,
                outline=outline,
                width=2,
                tags=("node",),
            )
            self.canvas.create_text(
                x,
                y,
                text=label,
                fill=TEXT_COLOR,
                font=("Segoe UI", 10, "bold"),
                tags=("node_label",),
            )
            if annotation:
                self.canvas.create_text(
                    x,
                    y + NODE_RADIUS + 12,
                    text=annotation,
                    fill=LABEL_COLOR,
                    font=("Consolas", 8),
                    tags=("annotation",),
                )

    def _node_style(self, node: Any) -> Tuple[str, str, str, str]:
        """Return ``(fill, outline, key_label, annotation)`` for *node*."""
        # Choose AVL blue + height/bf annotation vs Red-Black RED/BLACK fill + colour label.
        if isinstance(self.tree, AVLTree):
            assert isinstance(node, AVLNode)
            bf: int = self.tree._balance_factor(node)
            annotation = f"h={node.height} bf={bf}"
            return AVL_FILL, AVL_OUTLINE, str(node.key), annotation

        assert isinstance(node, RBNode)
        fill = RB_RED_FILL if node.color == RED else RB_BLACK_FILL
        annotation = node.color
        return fill, RB_OUTLINE, str(node.key), annotation

    def _update_scroll_region(
        self,
        positions: List[Tuple[Any, float, float]],
    ) -> None:
        """Expand the scrollable region to fit every drawn node."""
        # Update canvas scrollregion with padding around outermost node bounds.
        if not positions:
            return
        xs = [p[1] for p in positions]
        ys = [p[2] for p in positions]
        self.canvas.configure(
            scrollregion=(
                min(xs) - NODE_RADIUS - 20,
                min(ys) - NODE_RADIUS - 20,
                max(xs) + NODE_RADIUS + 20,
                max(ys) + NODE_RADIUS + 40,
            )
        )

    # ------------------------------------------------------------------
    # Polymorphic node accessors
    # ------------------------------------------------------------------

    def _get_root(self) -> Any:
        return self.tree.root

    def _node_is_empty(self, node: Any) -> bool:
        if node is None:
            return True
        if isinstance(self.tree, RedBlackTree):
            return self.tree._is_nil(node)
        return False

    def _left_of(self, node: Any) -> Any:
        return node.left

    def _right_of(self, node: Any) -> Any:
        return node.right

    def _collect_inorder_nodes(self, node: Any, out: List[Any]) -> None:
        if self._node_is_empty(node):
            return
        self._collect_inorder_nodes(self._left_of(node), out)
        out.append(node)
        self._collect_inorder_nodes(self._right_of(node), out)

    # ------------------------------------------------------------------
    # Application entry
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Start the Tkinter event loop."""
        self.root.mainloop()


def main(initial_mode: str = "AVL") -> None:
    """Bootstrap the visualizer window."""
    # Instantiate root Tk window, select best available ttk theme, and launch visualizer.
    window = tk.Tk()
    try:
        # Prefer native theme when available.
        style = ttk.Style(window)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")
    except tk.TclError:
        pass

    app = TreeVisualizerApp(window, initial_mode=initial_mode)
    app.run()


if __name__ == "__main__":
    main()
