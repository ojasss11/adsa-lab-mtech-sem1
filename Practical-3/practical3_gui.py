#!/usr/bin/env python3
"""
Practical 3 — AVL & Red-Black Trees  (single student entry point)

Run:
    python practical3_gui.py

Select AVL or Red-Black, then the existing visualizer in ``gui_app.py``
opens with that mode. Tree cores stay in ``avl_tree.py`` and
``red_black_tree.py``.
"""

from __future__ import annotations

import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from gui_app import TreeVisualizerApp

BG = "#0b1220"
CARD = "#1e293b"
CARD_BORDER = "#334155"
ACCENT = "#38bdf8"
TEXT = "#e2e8f0"
MUTED = "#94a3b8"


class Practical3Launcher:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Practical 3 – Self-Balancing Trees")
        self.root.geometry("560x420")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self._choice = tk.StringVar(value="AVL")
        self._child: tk.Toplevel | None = None
        self._build()

    def _build(self) -> None:
        tk.Label(
            self.root,
            text="Practical 3 – Self-Balancing Trees",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(22, 4))

        tk.Label(
            self.root,
            text="Select AVL or Red-Black, then Open demo.\n"
                 "The visualizer reuses gui_app.py; cores stay in avl_tree.py / red_black_tree.py.",
            font=("Segoe UI", 9),
            bg=BG,
            fg=MUTED,
            justify=tk.CENTER,
        ).pack(pady=(0, 16))

        options = [
            ("AVL Tree", "Height balance · LL / RR / LR / RL rotations", "AVL"),
            ("Red-Black Tree", "Colour balance · recolour + rotate (5 RB properties)", "RBT"),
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
            text="Only this file needs to be run  ·  python practical3_gui.py",
            font=("Segoe UI", 8),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(4, 12))

    def open_selected(self) -> None:
        if self._child is not None and self._child.winfo_exists():
            self._child.lift()
            return

        child = tk.Toplevel(self.root)
        self._child = child
        try:
            style = ttk.Style(child)
            if "vista" in style.theme_names():
                style.theme_use("vista")
            elif "clam" in style.theme_names():
                style.theme_use("clam")
        except tk.TclError:
            pass

        TreeVisualizerApp(child, initial_mode=self._choice.get())

        def _on_destroy(event: tk.Event) -> None:  # type: ignore[type-arg]
            if event.widget is child:
                self._child = None
                self.root.deiconify()
                self.root.lift()

        child.bind("<Destroy>", _on_destroy)
        self.root.withdraw()


def main() -> None:
    root = tk.Tk()
    Practical3Launcher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
