"""Practical 1(a): Stack using an Array.

Aim:
    Implement a fixed-capacity LIFO stack on a pre-allocated array with
    push, pop, peek, is_empty and is_full, raising exceptions on overflow
    and underflow.

Complexity:
    push / pop / peek / is_empty / is_full : O(1) time, O(1) extra space
    storage                                : O(capacity), allocated up front

Usage:
    python 1a_stack_using_array.py           # self-check, then interactive menu
    python 1a_stack_using_array.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import Any, Iterator


class StackOverflowError(Exception):
    """Raised when pushing onto a full stack."""


class StackUnderflowError(Exception):
    """Raised when popping or peeking an empty stack."""


class ArrayStack:
    """Fixed-capacity LIFO stack backed by a pre-allocated array."""

    def __init__(self, capacity: int) -> None:
        # Validate positive capacity before pre-allocating fixed backing list
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self._data: list = [None] * capacity
        self._capacity = capacity
        # _top = -1 represents an empty stack
        self._top = -1

    @property
    def capacity(self) -> int:
        return self._capacity

    def is_empty(self) -> bool:
        return self._top == -1

    def is_full(self) -> bool:
        return self._top == self._capacity - 1

    def push(self, item: Any) -> None:
        # Raise StackOverflowError before advancing _top past capacity - 1
        if self.is_full():
            raise StackOverflowError(
                f"cannot push {item!r}: stack is full (capacity {self._capacity})"
            )
        # Advance _top first so _top always points to the newest element
        self._top += 1
        self._data[self._top] = item

    def pop(self) -> Any:
        # Raise StackUnderflowError when stack has no elements
        if self.is_empty():
            raise StackUnderflowError("cannot pop: stack is empty")
        # Clear popped slot to avoid retaining stale object references
        item = self._data[self._top]
        self._data[self._top] = None
        self._top -= 1
        return item

    def peek(self) -> Any:
        # Guard against peeking an empty stack
        if self.is_empty():
            raise StackUnderflowError("cannot peek: stack is empty")
        return self._data[self._top]

    def __len__(self) -> int:
        return self._top + 1

    def __iter__(self) -> Iterator[Any]:
        """Yields items from top to bottom."""
        # Traverse backing array in LIFO order from _top down to index 0
        for i in range(self._top, -1, -1):
            yield self._data[i]

    def __repr__(self) -> str:
        items = self._data[: self._top + 1]
        return f"ArrayStack(bottom->top={items}, top={self._top})"


def demo() -> None:
    """Deterministic walkthrough of every operation, including error cases."""
    print("=" * 55)
    print("  PRACTICAL 1(a): STACK USING ARRAY  (capacity = 3)")
    print("=" * 55)

    # Walkthrough: fill stack to capacity, trigger overflow, then drain to underflow
    stack = ArrayStack(capacity=3)
    print(f"{'initial':<12}: {stack} | empty={stack.is_empty()}")

    for value in (10, 20, 30):
        stack.push(value)
        print(f"{f'push({value})':<12}: {stack}")

    print(f"{'is_full()':<12}: {stack.is_full()}")

    # Verify pushing onto a full stack raises StackOverflowError
    try:
        stack.push(40)
    except StackOverflowError as err:
        print(f"{'push(40)':<12}: OVERFLOW -> {err}")

    print(f"{'peek()':<12}: {stack.peek()}")
    print(f"{'pop()':<12}: {stack.pop()}  -> {stack}")
    print(f"{'pop()':<12}: {stack.pop()}  -> {stack}")
    print(f"{'pop()':<12}: {stack.pop()}  -> {stack}")

    # Verify popping from an empty stack raises StackUnderflowError
    try:
        stack.pop()
    except StackUnderflowError as err:
        print(f"{'pop()':<12}: UNDERFLOW -> {err}")

    print(f"{'final':<12}: size={len(stack)}, empty={stack.is_empty()}")


def self_check() -> None:
    """Assert-based regression checks."""
    # Verify LIFO ordering, full/empty states, and iteration order
    s = ArrayStack(4)
    for v in "ABCD":
        s.push(v)
    assert list(s) == ["D", "C", "B", "A"] and s.is_full()
    assert [s.pop() for _ in range(4)] == ["D", "C", "B", "A"] and s.is_empty()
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


def _ask_capacity(default: int = 5) -> int:
    # Accept empty input for default capacity or a positive integer string
    while True:
        text = _ask(f"Enter stack capacity (positive integer, Enter for {default}): ")
        if text == "":
            return default
        if text.isdigit() and int(text) > 0:
            return int(text)
        print("  Invalid capacity. Please enter a positive integer.")


def _display(stack: ArrayStack) -> None:
    # Render stack vertically from top element down to bottom
    if stack.is_empty():
        print(f"  Stack is empty (size 0/{stack.capacity})")
        return
    print(f"  Stack (top -> bottom), size {len(stack)}/{stack.capacity}:")
    for i, item in enumerate(stack):
        print(f"    | {item!s:^8} |" + ("  <- top" if i == 0 else ""))
    print("    +----------+")


def menu() -> None:
    """Interactive array-stack menu; invalid input never raises."""
    options = ["Push", "Pop", "Peek", "Display", "Quick Demo", "Exit"]
    # Run interactive menu loop and handle overflow/underflow/EOF gracefully
    try:
        stack = ArrayStack(_ask_capacity())
        while True:
            print(f"\n------ ARRAY STACK MENU (capacity {stack.capacity}) ------")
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
            except (StackOverflowError, StackUnderflowError) as err:
                print(f"  Error: {err}")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    # Parse --demo flag to run either automated demo or interactive menu
    parser = argparse.ArgumentParser(description="Practical 1(a): Stack using an Array")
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
