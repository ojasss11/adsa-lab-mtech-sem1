"""
Practical 1 implementations — independently readable ADT modules.

Students should run ``python practical1_gui.py`` from Practical-1/.
Each file here remains a standalone, viva-friendly program.
"""

# Re-export the four standalone ADT implementations under distinct aliases
from .circular_array_queue import CircularQueue
from .linkedlist_queue import Queue as LinkedListQueue
from .stack_using_array import Stack as ArrayStack
from .stack_using_linkedlist import Stack as LinkedListStack

# Expose public package symbols for explicit package imports
__all__ = [
    "ArrayStack",
    "LinkedListStack",
    "CircularQueue",
    "LinkedListQueue",
]
