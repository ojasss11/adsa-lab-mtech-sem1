#!/usr/bin/env python3
"""
Practical 1 — Stacks & Queues  (single student entry point)

Run:
    python practical1_gui.py

This window lets you pick one of four implementations. Each ADT lives in
``implementations/`` and is imported as-is (not merged into one class).
Operation output from those modules is shown in an embedded console.
"""

from __future__ import annotations

import sys
from contextlib import contextmanager
from io import StringIO
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

# Ensure Practical-1/ is on sys.path so implementations/ imports resolve directly
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from implementations.circular_array_queue import CircularQueue
from implementations.linkedlist_queue import Queue as LinkedListQueue
from implementations.stack_using_array import Stack as ArrayStack
from implementations.stack_using_linkedlist import Stack as LinkedListStack

# ---------------------------------------------------------------------------
# Dark-friendly palette (standard-library Tkinter only)
# ---------------------------------------------------------------------------

BG = "#0b1220"
CARD = "#1e293b"
CARD_BORDER = "#334155"
ACCENT = "#38bdf8"
TEXT = "#e2e8f0"
MUTED = "#94a3b8"
SUCCESS = "#4ade80"
DANGER = "#f87171"
WARN = "#fbbf24"
CONSOLE_BG = "#020617"
CELL_EMPTY = "#1e293b"
CELL_FILL = "#1e3a5f"
BTN_PRIMARY = "#2563eb"
BTN_DANGER = "#dc2626"
BTN_PEEK = "#7c3aed"
BTN_DISPLAY = "#0e7490"
BTN_SIZE = "#047857"
BTN_WARN = "#b45309"
BTN_FULL = "#c2410c"


def parse_value(raw: str):
    """Match the CLI modules: empty is invalid, ints preferred, else string."""
    # Strip surrounding whitespace, reject empty input, and prefer int parsing
    text = raw.strip()
    if text == "":
        return None
    try:
        return int(text)
    except ValueError:
        return text


@contextmanager
def capture_prints():
    """Temporarily capture stdout from the imported ADT methods."""
    # Redirect sys.stdout into an in-memory buffer, always restoring on exit
    buffer = StringIO()
    old = sys.stdout
    sys.stdout = buffer
    try:
        yield buffer
    finally:
        sys.stdout = old


class DemoWindow:
    """Shared chrome for each implementation's child window."""

    def __init__(self, master: tk.Tk, title: str, subtitle: str, geometry: str):
        # Create child Toplevel window bound to the main launcher
        self.win = tk.Toplevel(master)
        self.win.title(title)
        self.win.geometry(geometry)
        self.win.configure(bg=BG)
        self.win.transient(master)

        # Header title and subtitle banner
        tk.Label(
            self.win,
            text=title,
            font=("Segoe UI", 16, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(16, 2))

        tk.Label(
            self.win,
            text=subtitle,
            font=("Segoe UI", 9),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(0, 10))

        # Value input bar for push / enqueue operations
        self.input_row = tk.Frame(self.win, bg=BG)
        self.input_row.pack(pady=4)

        tk.Label(
            self.input_row,
            text="Value:",
            font=("Segoe UI", 11),
            bg=BG,
            fg=TEXT,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.entry = tk.Entry(
            self.input_row,
            font=("Consolas", 12),
            width=22,
            relief=tk.FLAT,
            bg=CARD,
            fg=TEXT,
            insertbackground=TEXT,
        )
        self.entry.pack(side=tk.LEFT)
        self.entry.focus()

        # Two button rows: primary mutations on row 1, inspection queries on row 2
        self.btn_row1 = tk.Frame(self.win, bg=BG)
        self.btn_row1.pack(pady=(10, 4))
        self.btn_row2 = tk.Frame(self.win, bg=BG)
        self.btn_row2.pack(pady=(0, 8))

        # Card container populated by subclasses with array/linked-list visuals
        self.visual_card = tk.Frame(self.win, bg=CARD, highlightbackground=CARD_BORDER, highlightthickness=1)
        self.visual_card.pack(fill=tk.X, padx=24, pady=6)

        # Status feedback label
        self.status = tk.Label(
            self.win,
            text="Ready.",
            font=("Segoe UI", 10),
            bg=BG,
            fg=MUTED,
            wraplength=640,
        )
        self.status.pack(pady=6)

        # Embedded scrollable console displaying print() output from ADT modules
        console_frame = tk.Frame(self.win, bg=CARD, highlightbackground=CARD_BORDER, highlightthickness=1)
        console_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=(4, 16))

        tk.Label(
            console_frame,
            text="Implementation console  (output from the ADT module)",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(anchor="w", padx=10, pady=(8, 2))

        self.console = tk.Text(
            console_frame,
            height=12,
            font=("Consolas", 9),
            bg=CONSOLE_BG,
            fg=TEXT,
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED,
        )
        scroll = ttk.Scrollbar(console_frame, command=self.console.yview)
        self.console.configure(yscrollcommand=scroll.set)
        self.console.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=(0, 10))
        scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=(0, 10), padx=(0, 8))

    def make_button(self, parent, text, command, color):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor="hand2",
        )
        btn.pack(side=tk.LEFT, padx=4)
        return btn

    def set_status(self, text, kind="info"):
        colors = {"info": MUTED, "success": SUCCESS, "error": DANGER, "warn": WARN}
        self.status.config(text=text, fg=colors.get(kind, MUTED))

    def append_console(self, text):
        if not text:
            return
        # Temporarily unlock read-only Text widget to append text and auto-scroll
        self.console.config(state=tk.NORMAL)
        self.console.insert(tk.END, text)
        if not text.endswith("\n"):
            self.console.insert(tk.END, "\n")
        self.console.see(tk.END)
        self.console.config(state=tk.DISABLED)

    def run_adt(self, fn):
        """Call an ADT method and pipe its print() output into the console."""
        # Run ADT call inside stdout capture so CLI output mirrors into the GUI
        with capture_prints() as buf:
            result = fn()
        self.append_console(buf.getvalue())
        return result

    def read_value(self, verb="enter"):
        value = parse_value(self.entry.get())
        if value is None:
            msg = f"Please {verb} a value."
            self.set_status(msg, "error")
            messagebox.showwarning("Input Required", msg, parent=self.win)
            return None
        return value


# ---------------------------------------------------------------------------
# Four child demos — presentation only; ADT logic stays in implementations/
# ---------------------------------------------------------------------------

class ArrayStackWindow(DemoWindow):
    def __init__(self, master, capacity):
        super().__init__(
            master,
            "Array Stack",
            f"LIFO · fixed capacity = {capacity} · overflow / underflow",
            "720x640",
        )
        # Instantiate underlying ArrayStack and bind operation buttons + Enter key
        self.stack = ArrayStack(capacity)
        self.entry.bind("<Return>", lambda _e: self.do_push())
        self.make_button(self.btn_row1, "Push", self.do_push, BTN_PRIMARY)
        self.make_button(self.btn_row1, "Pop", self.do_pop, BTN_DANGER)
        self.make_button(self.btn_row1, "Peek", self.do_peek, BTN_PEEK)
        self.make_button(self.btn_row1, "Display", self.do_display, BTN_DISPLAY)
        self.make_button(self.btn_row2, "Size", self.do_size, BTN_SIZE)
        self.make_button(self.btn_row2, "is_empty", self.do_is_empty, BTN_WARN)
        self.make_button(self.btn_row2, "is_full", self.do_is_full, BTN_FULL)

        tk.Label(
            self.visual_card,
            text="Array visualization",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(anchor="w", padx=12, pady=(8, 0))
        # Canvas for drawing fixed-size array cells and the TOP pointer label
        self.canvas = tk.Canvas(self.visual_card, height=90, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=8, pady=8)
        self.canvas.bind("<Configure>", lambda _e: self.refresh())
        self.info = tk.Label(self.visual_card, text="", font=("Segoe UI", 9), bg=CARD, fg=MUTED)
        self.info.pack(anchor="w", padx=12, pady=(0, 8))
        self.append_console(f"Stack created with capacity = {capacity}\n")

    def refresh(self):
        # Clear canvas and compute responsive cell geometry from current width
        self.canvas.delete("all")
        n = self.stack.capacity
        w = max(self.canvas.winfo_width(), 640)
        margin, gap = 16, 6
        cell = max(36, (w - 2 * margin - gap * (n - 1)) // n)
        total = n * cell + (n - 1) * gap
        x0 = max(margin, (w - total) // 2)
        y1, y2 = 28, 72
        # Draw each array slot, its index, stored value, and TOP indicator
        for i in range(n):
            x1 = x0 + i * (cell + gap)
            x2 = x1 + cell
            filled = self.stack.arr[i] is not None
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=CELL_FILL if filled else CELL_EMPTY,
                outline=ACCENT if filled else CARD_BORDER,
                width=2,
            )
            self.canvas.create_text((x1 + x2) / 2, 14, text=str(i), fill=MUTED, font=("Segoe UI", 8))
            if filled:
                self.canvas.create_text(
                    (x1 + x2) / 2, (y1 + y2) / 2,
                    text=str(self.stack.arr[i]),
                    fill=TEXT,
                    font=("Consolas", 10, "bold"),
                )
            if i == self.stack.top and not self.stack.is_empty():
                self.canvas.create_text((x1 + x2) / 2, 82, text="TOP", fill=ACCENT, font=("Segoe UI", 8, "bold"))
        self.info.config(
            text=(
                f"Size: {self.stack.size()} / {self.stack.capacity}   |   "
                f"Empty: {self.stack.is_empty()}   |   Full: {self.stack.is_full()}   |   "
                f"top index: {self.stack.top}"
            )
        )

    def do_push(self):
        # Validate input, invoke ArrayStack.push, and alert on overflow
        value = self.read_value("enter a value to push")
        if value is None:
            return
        ok = self.run_adt(lambda: self.stack.push(value))
        if not ok:
            msg = f"Overflow! Stack is full (capacity = {self.stack.capacity}). Cannot push {value}."
            self.set_status(msg, "error")
            messagebox.showerror("Overflow", msg, parent=self.win)
            self.refresh()
            return
        self.entry.delete(0, tk.END)
        self.refresh()
        self.set_status(f"Successfully pushed: {value}", "success")

    def do_pop(self):
        value = self.run_adt(self.stack.pop)
        if value is None:
            msg = "Underflow! Stack is empty. Cannot pop."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Successfully popped: {value}", "success")
        self.refresh()

    def do_peek(self):
        value = self.run_adt(self.stack.peek)
        if value is None:
            msg = "Stack is empty. Nothing to peek."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Top element (peek): {value}", "success")

    def do_display(self):
        self.run_adt(self.stack.display)
        self.refresh()
        self.set_status("Display refreshed.", "info")

    def do_size(self):
        self.set_status(
            f"Current size: {self.stack.size()} / {self.stack.capacity}",
            "info",
        )

    def do_is_empty(self):
        self.set_status(f"is_empty: {self.stack.is_empty()}", "info")

    def do_is_full(self):
        self.set_status(f"is_full: {self.stack.is_full()}", "info")


class LinkedListStackWindow(DemoWindow):
    def __init__(self, master):
        super().__init__(
            master,
            "Linked-List Stack",
            "LIFO · Top = head of the list · no fixed capacity",
            "720x580",
        )
        # Instantiate LinkedListStack and bind action buttons + Enter shortcut
        self.stack = LinkedListStack()
        self.entry.bind("<Return>", lambda _e: self.do_push())
        self.make_button(self.btn_row1, "Push", self.do_push, BTN_PRIMARY)
        self.make_button(self.btn_row1, "Pop", self.do_pop, BTN_DANGER)
        self.make_button(self.btn_row1, "Peek", self.do_peek, BTN_PEEK)
        self.make_button(self.btn_row1, "Display", self.do_display, BTN_DISPLAY)
        self.make_button(self.btn_row2, "Size", self.do_size, BTN_SIZE)
        self.make_button(self.btn_row2, "is_empty", self.do_is_empty, BTN_WARN)

        tk.Label(
            self.visual_card,
            text="Linked list visualization",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(anchor="w", padx=12, pady=(8, 0))
        self.chain = tk.Label(
            self.visual_card,
            text="Top -> None",
            font=("Consolas", 12, "bold"),
            bg=CARD,
            fg=ACCENT,
            wraplength=640,
            justify=tk.LEFT,
        )
        self.chain.pack(anchor="w", padx=12, pady=(4, 10))
        self.append_console("Stack created (grows dynamically — no fixed capacity).\n")
        self.refresh()

    def chain_text(self):
        if self.stack.is_empty():
            return "Top -> None"
        # Walk linked nodes from top to None to render visual pointer chain
        parts = ["Top"]
        current = self.stack.top
        while current is not None:
            parts.append(f"[{current.data}]")
            current = current.next
        parts.append("None")
        return " -> ".join(parts)

    def refresh(self):
        self.chain.config(text=self.chain_text())

    def do_push(self):
        # Validate input, invoke ArrayStack.push, and alert on overflow
        value = self.read_value("enter a value to push")
        if value is None:
            return
        self.run_adt(lambda: self.stack.push(value))
        self.entry.delete(0, tk.END)
        self.refresh()
        self.set_status(f"Successfully pushed: {value}", "success")

    def do_pop(self):
        value = self.run_adt(self.stack.pop)
        if value is None:
            msg = "Underflow! Stack is empty. Cannot pop."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Successfully popped: {value}", "success")
        self.refresh()

    def do_peek(self):
        value = self.run_adt(self.stack.peek)
        if value is None:
            msg = "Underflow! Stack is empty. Nothing to peek."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Top element (peek): {value}", "success")

    def do_display(self):
        self.run_adt(self.stack.display)
        self.refresh()
        self.set_status("Display refreshed.", "info")

    def do_size(self):
        self.set_status(f"Current size: {self.stack.size()}", "info")

    def do_is_empty(self):
        self.set_status(f"is_empty: {self.stack.is_empty()}", "info")


class CircularQueueWindow(DemoWindow):
    def __init__(self, master, capacity):
        super().__init__(
            master,
            "Circular Array Queue",
            f"FIFO · capacity = {capacity} · Front & Rear wrap with modulo",
            "760x680",
        )
        # Instantiate CircularQueue and wire queue operations + Enter key
        self.queue = CircularQueue(capacity)
        self.entry.bind("<Return>", lambda _e: self.do_enqueue())
        self.make_button(self.btn_row1, "Enqueue", self.do_enqueue, BTN_PRIMARY)
        self.make_button(self.btn_row1, "Dequeue", self.do_dequeue, BTN_DANGER)
        self.make_button(self.btn_row1, "Peek", self.do_peek, BTN_PEEK)
        self.make_button(self.btn_row1, "Display", self.do_display, BTN_DISPLAY)
        self.make_button(self.btn_row2, "Size", self.do_size, BTN_SIZE)
        self.make_button(self.btn_row2, "is_empty", self.do_is_empty, BTN_WARN)
        self.make_button(self.btn_row2, "is_full", self.do_is_full, BTN_FULL)

        tk.Label(
            self.visual_card,
            text="Circular array visualization",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(anchor="w", padx=12, pady=(8, 0))
        self.canvas = tk.Canvas(self.visual_card, height=120, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=8, pady=6)
        self.canvas.bind("<Configure>", lambda _e: self.refresh())
        self.fifo = tk.Label(self.visual_card, text="", font=("Consolas", 10, "bold"), bg=CARD, fg=ACCENT)
        self.fifo.pack(anchor="w", padx=12)
        self.info = tk.Label(self.visual_card, text="", font=("Segoe UI", 9), bg=CARD, fg=MUTED)
        self.info.pack(anchor="w", padx=12, pady=(2, 8))
        self.append_console(f"Circular queue created with capacity = {capacity}\n")
        self.refresh()

    def refresh(self):
        # Clear canvas and compute responsive slot dimensions for circular array
        self.canvas.delete("all")
        n = self.queue.capacity
        w = max(self.canvas.winfo_width(), 680)
        margin, gap = 16, 6
        cell = max(36, (w - 2 * margin - gap * (n - 1)) // n)
        total = n * cell + (n - 1) * gap
        x0 = max(margin, (w - total) // 2)
        y1, y2 = 28, 72
        # Draw each physical slot and annotate Front / Rear / F / R pointers
        for i in range(n):
            x1 = x0 + i * (cell + gap)
            x2 = x1 + cell
            filled = self.queue.arr[i] is not None
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=CELL_FILL if filled else CELL_EMPTY,
                outline=ACCENT if filled else CARD_BORDER,
                width=2,
            )
            self.canvas.create_text((x1 + x2) / 2, 14, text=str(i), fill=MUTED, font=("Segoe UI", 8))
            if filled:
                self.canvas.create_text(
                    (x1 + x2) / 2, (y1 + y2) / 2,
                    text=str(self.queue.arr[i]),
                    fill=TEXT,
                    font=("Consolas", 10, "bold"),
                )
            cx = (x1 + x2) / 2
            is_front = (not self.queue.is_empty()) and i == self.queue.front
            is_rear = (not self.queue.is_empty()) and i == self.queue.rear
            if is_front and is_rear:
                self.canvas.create_text(cx, 88, text="F / R", fill=ACCENT, font=("Segoe UI", 8, "bold"))
            elif is_front:
                self.canvas.create_text(cx, 88, text="Front", fill=SUCCESS, font=("Segoe UI", 8, "bold"))
            elif is_rear:
                self.canvas.create_text(cx, 88, text="Rear", fill=DANGER, font=("Segoe UI", 8, "bold"))

        # Update logical FIFO sequence label and pointer/capacity summary
        elements = self.queue.get_elements()
        if not elements:
            self.fifo.config(text="Queue (front → rear): empty")
        else:
            self.fifo.config(text="Queue (front → rear): " + " → ".join(str(v) for v in elements))
        self.info.config(
            text=(
                f"Front: {self.queue.front}    Rear: {self.queue.rear}    |    "
                f"Size: {self.queue.size()} / {self.queue.capacity}    |    "
                f"Empty: {self.queue.is_empty()}    Full: {self.queue.is_full()}"
            )
        )

    def do_enqueue(self):
        # Validate input, invoke CircularQueue.enqueue, and alert on overflow
        value = self.read_value("enter a value to enqueue")
        if value is None:
            return
        ok = self.run_adt(lambda: self.queue.enqueue(value))
        if not ok:
            msg = (
                f"Overflow! Queue is full (capacity = {self.queue.capacity}). "
                f"Cannot enqueue {value}."
            )
            self.set_status(msg, "error")
            messagebox.showerror("Overflow", msg, parent=self.win)
            self.refresh()
            return
        self.entry.delete(0, tk.END)
        self.refresh()
        self.set_status(f"Successfully enqueued: {value}", "success")

    def do_dequeue(self):
        value = self.run_adt(self.queue.dequeue)
        if value is None:
            msg = "Underflow! Queue is empty. Cannot dequeue."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Successfully dequeued: {value}", "success")
        self.refresh()

    def do_peek(self):
        value = self.run_adt(self.queue.peek)
        if value is None:
            msg = "Underflow! Queue is empty. Nothing to peek."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Front element (peek): {value}", "success")

    def do_display(self):
        self.run_adt(self.queue.display)
        self.refresh()
        self.set_status("Display refreshed.", "info")

    def do_size(self):
        self.set_status(f"Current size: {self.queue.size()} / {self.queue.capacity}", "info")

    def do_is_empty(self):
        self.set_status(f"is_empty: {self.queue.is_empty()}", "info")

    def do_is_full(self):
        self.set_status(f"is_full: {self.queue.is_full()}", "info")


class LinkedListQueueWindow(DemoWindow):
    def __init__(self, master):
        super().__init__(
            master,
            "Linked-List Queue",
            "FIFO · Front = head · Rear = tail · no fixed capacity",
            "720x580",
        )
        # Instantiate LinkedListQueue and bind operation buttons + Enter shortcut
        self.queue = LinkedListQueue()
        self.entry.bind("<Return>", lambda _e: self.do_enqueue())
        self.make_button(self.btn_row1, "Enqueue", self.do_enqueue, BTN_PRIMARY)
        self.make_button(self.btn_row1, "Dequeue", self.do_dequeue, BTN_DANGER)
        self.make_button(self.btn_row1, "Peek", self.do_peek, BTN_PEEK)
        self.make_button(self.btn_row1, "Display", self.do_display, BTN_DISPLAY)
        self.make_button(self.btn_row2, "Size", self.do_size, BTN_SIZE)
        self.make_button(self.btn_row2, "is_empty", self.do_is_empty, BTN_WARN)

        tk.Label(
            self.visual_card,
            text="Linked list visualization",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(anchor="w", padx=12, pady=(8, 0))
        self.chain = tk.Label(
            self.visual_card,
            text="Front -> None",
            font=("Consolas", 12, "bold"),
            bg=CARD,
            fg=ACCENT,
            wraplength=640,
            justify=tk.LEFT,
        )
        self.chain.pack(anchor="w", padx=12, pady=(4, 10))
        self.append_console("Queue created (grows dynamically — no fixed capacity).\n")
        self.refresh()

    def chain_text(self):
        if self.queue.is_empty():
            return "Front -> None"
        # Walk nodes from front to None, tagging the active rear node
        parts = ["Front"]
        current = self.queue.front
        while current is not None:
            tag = f"[{current.data}]"
            if current is self.queue.rear:
                tag += "(Rear)"
            parts.append(tag)
            current = current.next
        parts.append("None")
        return " -> ".join(parts)

    def refresh(self):
        self.chain.config(text=self.chain_text())

    def do_enqueue(self):
        value = self.read_value("enter a value to enqueue")
        if value is None:
            return
        self.run_adt(lambda: self.queue.enqueue(value))
        self.entry.delete(0, tk.END)
        self.refresh()
        self.set_status(f"Successfully enqueued: {value}", "success")

    def do_dequeue(self):
        value = self.run_adt(self.queue.dequeue)
        if value is None:
            msg = "Underflow! Queue is empty. Cannot dequeue."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Successfully dequeued: {value}", "success")
        self.refresh()

    def do_peek(self):
        value = self.run_adt(self.queue.peek)
        if value is None:
            msg = "Underflow! Queue is empty. Nothing to peek."
            self.set_status(msg, "error")
            messagebox.showerror("Underflow", msg, parent=self.win)
        else:
            self.set_status(f"Front element (peek): {value}", "success")

    def do_display(self):
        self.run_adt(self.queue.display)
        self.refresh()
        self.set_status("Display refreshed.", "info")

    def do_size(self):
        self.set_status(f"Current size: {self.queue.size()}", "info")

    def do_is_empty(self):
        self.set_status(f"is_empty: {self.queue.is_empty()}", "info")


# ---------------------------------------------------------------------------
# Launcher
# ---------------------------------------------------------------------------

class Practical1Launcher:
    OPTIONS = [
        ("Array Stack", "Fixed-capacity LIFO · push / pop / peek", "array"),
        ("Linked-List Stack", "Dynamic LIFO · top = list head", "ll_stack"),
        ("Circular Array Queue", "Fixed FIFO · front/rear wrap-around", "circ"),
        ("Linked-List Queue", "Dynamic FIFO · front & rear pointers", "ll_queue"),
    ]

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Practical 1 – Stacks & Queues")
        self.root.geometry("560x520")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self._choice = tk.StringVar(value="array")
        self._build()

    def _build(self):
        # Build launcher header, ADT radio-button cards, and Open demo button
        tk.Label(
            self.root,
            text="Practical 1 – Stacks & Queues",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(22, 4))

        tk.Label(
            self.root,
            text="Select one implementation, then Open demo.\n"
                 "Each ADT is a separate module under implementations/.",
            font=("Segoe UI", 9),
            bg=BG,
            fg=MUTED,
            justify=tk.CENTER,
        ).pack(pady=(0, 16))

        # Render one selectable card per ADT option
        for title, hint, key in self.OPTIONS:
            card = tk.Frame(self.root, bg=CARD, highlightbackground=CARD_BORDER, highlightthickness=1)
            card.pack(fill=tk.X, padx=36, pady=5)
            rb = tk.Radiobutton(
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
            )
            rb.pack(anchor="w", padx=14, pady=(8, 0))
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
            text="Only this file needs to be run  ·  python practical1_gui.py",
            font=("Segoe UI", 8),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(4, 12))

    def _ask_capacity(self, title, prompt):
        # Prompt for positive capacity capped at 20 so canvas slots remain readable
        while True:
            value = simpledialog.askinteger(
                title,
                prompt,
                parent=self.root,
                minvalue=1,
                maxvalue=20,
                initialvalue=5,
            )
            if value is None:
                return None
            if value >= 1:
                return value

    def open_selected(self):
        # Open the chosen demo window, prompting capacity for array-backed ADTs
        key = self._choice.get()
        if key == "array":
            cap = self._ask_capacity(
                "Stack Capacity",
                "Enter the capacity of the array stack\n(positive integer):",
            )
            if cap is None:
                return
            ArrayStackWindow(self.root, cap)
        elif key == "ll_stack":
            LinkedListStackWindow(self.root)
        elif key == "circ":
            cap = self._ask_capacity(
                "Queue Capacity",
                "Enter the capacity of the circular queue\n(positive integer):",
            )
            if cap is None:
                return
            CircularQueueWindow(self.root, cap)
        else:
            LinkedListQueueWindow(self.root)


def main():
    # Initialize Tk root window and enter main GUI event loop
    root = tk.Tk()
    Practical1Launcher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
