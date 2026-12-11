#!/usr/bin/env python3
"""
Practical 2 — BST & Threaded BST  (single student entry point)

Run:
    python practical2_gui.py

Select Binary Search Tree or Right Single-Threaded BST. Each visualizer
is imported from its original module (``bst.py`` / ``threaded_bst.py``)
so the ADT code stays independently readable for viva.
"""

from __future__ import annotations

import sys
from pathlib import Path
import tkinter as tk

# Add Practical-2 directory to sys.path so bst and threaded_bst import cleanly from any cwd.
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from bst import BSTVisualizerApp
from threaded_bst import TBSTVisualizerApp

# Dark slate palette shared across the launcher cards and primary action button.
BG = "#0b1220"
CARD = "#1e293b"
CARD_BORDER = "#334155"
ACCENT = "#38bdf8"
TEXT = "#e2e8f0"
MUTED = "#94a3b8"


class Practical2Launcher:
    def __init__(self, root: tk.Tk) -> None:
        # Configure a fixed-size launcher window and track the selected visualizer / open child window.
        self.root = root
        self.root.title("Practical 2 – BST & Threaded Trees")
        self.root.geometry("560x420")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self._choice = tk.StringVar(value="bst")
        self._child: tk.Toplevel | None = None
        self._build()

    def _build(self) -> None:
        # Header title and subtitle explaining that visualizers come from their standalone modules.
        tk.Label(
            self.root,
            text="Practical 2 – BST & Threaded Trees",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(22, 4))

        tk.Label(
            self.root,
            text="Select one implementation, then Open demo.\n"
                 "Visualizers are launched from bst.py and threaded_bst.py.",
            font=("Segoe UI", 9),
            bg=BG,
            fg=MUTED,
            justify=tk.CENTER,
        ).pack(pady=(0, 16))

        # Render each tree variant as a bordered card containing a radio selector and feature hint.
        options = [
            ("Binary Search Tree", "Insert · Delete · Search · Inorder / Preorder / Postorder", "bst"),
            ("Right Single-Threaded BST", "Insert · Threaded inorder · Display · Exit", "tbst"),
        ]
        for title, hint, key in options:
            card = tk.Frame(self.root, bg=CARD, highlightbackground=CARD_BORDER, highlightthickness=1)
            card.pack(fill=tk.X, padx=36, pady=6)
            tk.Radiobutton(
                card,
                text=title,
                variable=self._choice,
                value=key,
                font=("Segoe UI", 12, "bold"),
                bg=CARD,
                fg=TEXT,
                selectcolor=BG,
                activebackground=CARD,
                activeforeground=ACCENT,
                highlightthickness=0,
                cursor="hand2",
            ).pack(anchor="w", padx=14, pady=(8, 0))
            tk.Label(card, text=hint, font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(
                anchor="w", padx=36, pady=(0, 10)
            )

        # Launch button and bottom usage hint.
        tk.Button(
            self.root,
            text="Open demo",
            command=self.open_selected,
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT,
            fg=BG,
            activebackground="#7dd3fc",
            relief=tk.FLAT,
            padx=28,
            pady=8,
            cursor="hand2",
        ).pack(pady=(18, 8))

        tk.Label(
            self.root,
            text="Only this file needs to be run  ·  python practical2_gui.py",
            font=("Segoe UI", 8),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(4, 12))

    def open_selected(self) -> None:
        # Enforce a single open demo window at a time; focus it if it already exists.
        if self._child is not None and self._child.winfo_exists():
            self._child.lift()
            return

        # Spawn the chosen visualizer inside a Toplevel window and hide the launcher meanwhile.
        child = tk.Toplevel(self.root)
        self._child = child
        key = self._choice.get()
        if key == "bst":
            BSTVisualizerApp(child)
        else:
            TBSTVisualizerApp(child)

        # Restore the launcher window once the child Toplevel itself is closed/destroyed.
        def _on_destroy(event: tk.Event) -> None:  # type: ignore[type-arg]
            if event.widget is child:
                self._child = None
                self.root.deiconify()
                self.root.lift()

        child.bind("<Destroy>", _on_destroy)
        self.root.withdraw()


def main() -> None:
    # Create the root Tk instance, mount the launcher, and enter the GUI event loop.
    root = tk.Tk()
    Practical2Launcher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
