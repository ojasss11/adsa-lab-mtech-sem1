"""Practical 1(b): Stack using a Linked List.

Aim:
    Implement an unbounded LIFO stack on a singly linked list (head = top)
    with push, pop, peek, is_empty and size, raising an exception on underflow.

Complexity:
    push / pop / peek / is_empty / size : O(1) time, O(1) extra space
    storage                             : O(n), one node (data + next) per item

Usage:
    python 1b_stack_using_linked_list.py           # self-check, then interactive menu
    python 1b_stack_using_linked_list.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import Any, Iterator, Optional


class StackUnderflowError(Exception):
    """Raised when popping or peeking an empty stack."""


class _Node:
    # __slots__ omits per-instance __dict__ to reduce node memory overhead
    __slots__ = ("data", "next")

    def __init__(self, data: Any, next_node: Optional["_Node"] = None) -> None:
        self.data = data
        self.next = next_node


class LinkedStack:
    """Unbounded LIFO stack backed by a singly linked list (head = top)."""

    def __init__(self) -> None:
        # Head pointer _top tracks the most recently pushed node (None when empty)
        self._top: Optional[_Node] = None
        self._size = 0

    def is_empty(self) -> bool:
        return self._top is None

    def size(self) -> int:
        return self._size

    def push(self, item: Any) -> None:
        # Prepend new node in O(1) by linking it to the current head (_top)
        self._top = _Node(item, self._top)
        self._size += 1

    def pop(self) -> Any:
        # Raise StackUnderflowError when _top is None
        if self.is_empty():
            raise StackUnderflowError("cannot pop: stack is empty")
        # Unlink head node and clear its next reference to aid garbage collection
        node = self._top
        self._top = node.next
        node.next = None
        self._size -= 1
        return node.data

    def peek(self) -> Any:
        # Guard against peeking an empty stack
        if self.is_empty():
            raise StackUnderflowError("cannot peek: stack is empty")
        return self._top.data

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Yields items from top to bottom."""
        # Walk singly linked nodes from _top down to None
        node = self._top
        while node is not None:
            yield node.data
            node = node.next

    def __repr__(self) -> str:
        chain = " -> ".join(str(v) for v in self)
        return f"top -> {chain} -> None" if chain else "top -> None"


def demo() -> None:
    """Deterministic walkthrough of every operation, including error cases."""
    print("=" * 55)
    print("  PRACTICAL 1(b): STACK USING LINKED LIST")
    print("=" * 55)

    # Walkthrough: push dynamically, drain via pop, and trigger underflow
    stack = LinkedStack()
    print(f"{'initial':<12}: {stack} | empty={stack.is_empty()}")

    for value in (10, 20, 30):
        stack.push(value)
        print(f"{f'push({value})':<12}: {stack}")

    print(f"{'size()':<12}: {stack.size()}")
    print(f"{'peek()':<12}: {stack.peek()}")
    print(f"{'pop()':<12}: {stack.pop()}  -> {stack}")

    stack.push(40)
    print(f"{'push(40)':<12}: {stack}")

    while not stack.is_empty():
        print(f"{'pop()':<12}: {stack.pop()}  -> {stack}")

    try:
        stack.pop()
    except StackUnderflowError as err:
        print(f"{'pop()':<12}: UNDERFLOW -> {err}")

    print(f"{'final':<12}: size={stack.size()}, empty={stack.is_empty()}")


def self_check() -> None:
    """Assert-based regression checks."""
    # Stress-test 1000 pushes and verify exact reverse LIFO pop sequence
    s = LinkedStack()
    for v in range(1, 1001):
        s.push(v)
    assert len(s) == 1000 and s.peek() == 1000
    assert [s.pop() for _ in range(1000)] == list(range(1000, 0, -1)) and s.is_empty()
    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def _parse_item(text: str) -> Any:
    """Integers are stored as int, anything else as the entered text."""
    try:
        return int(text)
    except ValueError:
        return text


def _display(stack: LinkedStack) -> None:
    if stack.is_empty():
        print("  Stack is empty (size 0)")
        return
    print(f"  Stack, size {stack.size()}: {stack}")


def menu() -> None:
    """Interactive linked-stack menu; invalid input never raises."""
    options = ["Push", "Pop", "Peek", "Display", "Quick Demo", "Exit"]
    stack = LinkedStack()
    # Interactive menu loop catching underflow errors and EOF/Ctrl+C
    try:
        while True:
            print("\n------ LINKED LIST STACK MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            try:
                if choice == "1":
                    text = _ask("Value to push: ")
                    if not text:
                        print("  Value cannot be empty.")
                        continue
                    stack.push(_parse_item(text))
                    print(f"  Pushed {text}.")
                elif choice == "2":
                    print(f"  Popped {stack.pop()}.")
                elif choice == "3":
                    print(f"  Top element: {stack.peek()}")
                elif choice == "4":
                    _display(stack)
                elif choice == "5":
                    demo()
                elif choice == "6":
                    print("Exiting.")
                    return
                else:
                    print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
            except StackUnderflowError as err:
                print(f"  Error: {err}")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    # Dispatch --demo mode or run self-check followed by interactive menu
    parser = argparse.ArgumentParser(description="Practical 1(b): Stack using a Linked List")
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
