"""Practical 1(c): Circular Queue using an Array.

Aim:
    Implement a fixed-capacity FIFO queue on a circular array, using
    (index + 1) % capacity for wrap-around, with enqueue, dequeue, peek,
    is_empty and is_full, raising exceptions on overflow and underflow.

Complexity:
    enqueue / dequeue / peek / is_empty / is_full : O(1) time, no shifting
    storage                                       : O(capacity), allocated up front

Usage:
    python 1c_circular_queue_using_array.py           # self-check, then interactive menu
    python 1c_circular_queue_using_array.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import Any, Iterator


class QueueOverflowError(Exception):
    """Raised when enqueuing into a full queue."""


class QueueUnderflowError(Exception):
    """Raised when dequeuing or peeking an empty queue."""


class CircularQueue:
    """Fixed-capacity FIFO queue on a circular array (modulo indexing)."""

    def __init__(self, capacity: int) -> None:
        # Validate positive capacity before allocating fixed circular buffer
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self._data: list = [None] * capacity
        self._capacity = capacity
        # _front=0 and _rear=-1 with _count=0 places the first enqueue at index 0
        self._front = 0
        self._rear = -1
        self._count = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    def is_empty(self) -> bool:
        return self._count == 0

    def is_full(self) -> bool:
        return self._count == self._capacity

    def enqueue(self, item: Any) -> None:
        # Reject insertion when _count == _capacity to prevent overwriting front items
        if self.is_full():
            raise QueueOverflowError(
                f"cannot enqueue {item!r}: queue is full (capacity {self._capacity})"
            )
        # Advance _rear circularly using modulo arithmetic for wrap-around
        self._rear = (self._rear + 1) % self._capacity
        self._data[self._rear] = item
        self._count += 1

    def dequeue(self) -> Any:
        # Reject removal when no items remain in the circular buffer
        if self.is_empty():
            raise QueueUnderflowError("cannot dequeue: queue is empty")
        # Clear front slot and wrap _front forward circularly in O(1)
        item = self._data[self._front]
        self._data[self._front] = None
        self._front = (self._front + 1) % self._capacity
        self._count -= 1
        return item

    def peek(self) -> Any:
        # Guard against peeking an empty circular queue
        if self.is_empty():
            raise QueueUnderflowError("cannot peek: queue is empty")
        return self._data[self._front]

    def raw_state(self) -> str:
        """Physical array layout with front/rear indices, for teaching."""
        cells = ", ".join("_" if v is None else str(v) for v in self._data)
        return f"[{cells}] front={self._front} rear={self._rear} count={self._count}"

    def __len__(self) -> int:
        return self._count

    def __iter__(self) -> Iterator[Any]:
        """Yields items from front to rear."""
        # Yield exactly _count elements starting from _front with modulo wrap-around
        for i in range(self._count):
            yield self._data[(self._front + i) % self._capacity]

    def __repr__(self) -> str:
        return f"CircularQueue(front->rear={list(self)})"


def demo() -> None:
    """Deterministic walkthrough of every operation, including error cases."""
    print("=" * 60)
    print("  PRACTICAL 1(c): CIRCULAR QUEUE USING ARRAY  (capacity = 4)")
    print("=" * 60)

    # Walkthrough: fill buffer, test overflow, dequeue, wrap rear around, then underflow
    queue = CircularQueue(capacity=4)
    print(f"{'initial':<13}: {queue.raw_state()}")

    for value in (10, 20, 30, 40):
        queue.enqueue(value)
        print(f"{f'enqueue({value})':<13}: {queue.raw_state()}")

    print(f"{'is_full()':<13}: {queue.is_full()}")

    try:
        queue.enqueue(50)
    except QueueOverflowError as err:
        print(f"{'enqueue(50)':<13}: OVERFLOW -> {err}")

    print(f"{'peek()':<13}: {queue.peek()}")
    print(f"{'dequeue()':<13}: {queue.dequeue()}  -> {queue.raw_state()}")
    print(f"{'dequeue()':<13}: {queue.dequeue()}  -> {queue.raw_state()}")

    print("\n-- wrap-around: rear moves from index 3 back to 0 and 1 --")
    # Reusing freed leading slots demonstrates circular wrap-around
    for value in (50, 60):
        queue.enqueue(value)
        print(f"{f'enqueue({value})':<13}: {queue.raw_state()}")

    print(f"{'logical order':<13}: {queue}")

    print()
    while not queue.is_empty():
        print(f"{'dequeue()':<13}: {queue.dequeue()}  -> {queue.raw_state()}")

    try:
        queue.dequeue()
    except QueueUnderflowError as err:
        print(f"{'dequeue()':<13}: UNDERFLOW -> {err}")


def self_check() -> None:
    """Assert-based regression checks: many wrap-arounds keep FIFO order."""
    # Interleave dequeues and enqueues across multiple wrap-arounds to verify FIFO
    q = CircularQueue(3)
    out = []
    for v in range(1, 11):
        if q.is_full():
            out.append(q.dequeue())
        q.enqueue(v)
    while not q.is_empty():
        out.append(q.dequeue())
    assert out == list(range(1, 11))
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
    while True:
        text = _ask(f"Enter queue capacity (positive integer, Enter for {default}): ")
        if text == "":
            return default
        if text.isdigit() and int(text) > 0:
            return int(text)
        print("  Invalid capacity. Please enter a positive integer.")


def _display(queue: CircularQueue) -> None:
    if queue.is_empty():
        print(f"  Queue is empty (size 0/{queue.capacity})")
    else:
        print(f"  Queue (front -> rear), size {len(queue)}/{queue.capacity}: {list(queue)}")
    print(f"  Raw array: {queue.raw_state()}")


def menu() -> None:
    """Interactive circular-queue menu; invalid input never raises."""
    options = ["Enqueue", "Dequeue", "Peek", "Display", "Quick Demo", "Exit"]
    # Interactive menu loop catching queue overflow/underflow and EOF
    try:
        queue = CircularQueue(_ask_capacity())
        while True:
            print(f"\n------ CIRCULAR QUEUE MENU (capacity {queue.capacity}) ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            try:
                if choice == "1":
                    text = _ask("Value to enqueue: ")
                    if not text:
                        print("  Value cannot be empty.")
                        continue
                    queue.enqueue(_parse_item(text))
                    print(f"  Enqueued {text}.")
                elif choice == "2":
                    print(f"  Dequeued {queue.dequeue()}.")
                elif choice == "3":
                    print(f"  Front element: {queue.peek()}")
                elif choice == "4":
                    _display(queue)
                elif choice == "5":
                    demo()
                elif choice == "6":
                    print("Exiting.")
                    return
                else:
                    print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
            except (QueueOverflowError, QueueUnderflowError) as err:
                print(f"  Error: {err}")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    # Dispatch --demo mode or run self-check followed by interactive menu
    parser = argparse.ArgumentParser(description="Practical 1(c): Circular Queue using an Array")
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
