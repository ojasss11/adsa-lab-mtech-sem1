"""Practical 1(d): Queue using a Linked List.

Aim:
    Implement an unbounded FIFO queue on a singly linked list with front and
    rear pointers, supporting enqueue, dequeue, peek, is_empty and size,
    raising an exception on underflow.

Complexity:
    enqueue / dequeue / peek / is_empty / size : O(1) time, O(1) extra space
    storage                                    : O(n), one node (data + next) per item

Usage:
    python 1d_queue_using_linked_list.py           # self-check, then interactive menu
    python 1d_queue_using_linked_list.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import Any, Iterator, Optional


class QueueUnderflowError(Exception):
    """Raised when dequeuing or peeking an empty queue."""


class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data: Any) -> None:
        self.data = data
        self.next: Optional["_Node"] = None


class LinkedQueue:
    """Unbounded FIFO queue backed by a singly linked list with front/rear pointers."""

    def __init__(self) -> None:
        # Track both _front (head) and _rear (tail) so enqueue and dequeue run in O(1)
        self._front: Optional[_Node] = None
        self._rear: Optional[_Node] = None
        self._size = 0

    def is_empty(self) -> bool:
        return self._front is None

    def size(self) -> int:
        return self._size

    def enqueue(self, item: Any) -> None:
        # Empty queue initializes both pointers; otherwise append after _rear in O(1)
        node = _Node(item)
        if self.is_empty():
            self._front = self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self) -> Any:
        # Raise QueueUnderflowError when _front is None
        if self.is_empty():
            raise QueueUnderflowError("cannot dequeue: queue is empty")
        # Detach front node and reset _rear to None if the queue just became empty
        node = self._front
        self._front = node.next
        if self._front is None:
            self._rear = None
        # Clear outgoing link on detached node and decrement element count
        node.next = None
        self._size -= 1
        return node.data

    def peek(self) -> Any:
        # Guard against peeking an empty linked queue
        if self.is_empty():
            raise QueueUnderflowError("cannot peek: queue is empty")
        return self._front.data

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Yields items from front to rear."""
        # Walk singly linked nodes from _front to _rear
        node = self._front
        while node is not None:
            yield node.data
            node = node.next

    def __repr__(self) -> str:
        if self.is_empty():
            return "front -> None <- rear"
        chain = " -> ".join(str(v) for v in self)
        return f"front -> {chain} <- rear"


def demo() -> None:
    """Deterministic walkthrough of every operation, including error cases."""
    print("=" * 55)
    print("  PRACTICAL 1(d): QUEUE USING LINKED LIST")
    print("=" * 55)

    # Walkthrough: enqueue, dequeue, underflow, and reuse after emptying
    queue = LinkedQueue()
    print(f"{'initial':<13}: {queue} | empty={queue.is_empty()}")

    for value in (10, 20, 30):
        queue.enqueue(value)
        print(f"{f'enqueue({value})':<13}: {queue}")

    print(f"{'size()':<13}: {queue.size()}")
    print(f"{'peek()':<13}: {queue.peek()}")
    print(f"{'dequeue()':<13}: {queue.dequeue()}  -> {queue}")

    queue.enqueue(40)
    print(f"{'enqueue(40)':<13}: {queue}")

    while not queue.is_empty():
        print(f"{'dequeue()':<13}: {queue.dequeue()}  -> {queue}")

    try:
        queue.dequeue()
    except QueueUnderflowError as err:
        print(f"{'dequeue()':<13}: UNDERFLOW -> {err}")

    # Verify _front and _rear recover properly when enqueuing into an emptied queue
    queue.enqueue(99)
    print(f"{'enqueue(99)':<13}: {queue}  (reuse after becoming empty)")


def self_check() -> None:
    """Assert-based regression checks."""
    # Verify FIFO order over 1000 items and _rear reset to None once emptied
    q = LinkedQueue()
    for v in range(1, 1001):
        q.enqueue(v)
    assert len(q) == 1000 and q.peek() == 1
    assert [q.dequeue() for _ in range(1000)] == list(range(1, 1001))
    assert q.is_empty() and q._rear is None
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


def _display(queue: LinkedQueue) -> None:
    if queue.is_empty():
        print("  Queue is empty (size 0)")
        return
    print(f"  Queue, size {queue.size()}: {queue}")


def menu() -> None:
    """Interactive linked-queue menu; invalid input never raises."""
    options = ["Enqueue", "Dequeue", "Peek", "Display", "Quick Demo", "Exit"]
    queue = LinkedQueue()
    # Interactive menu loop catching queue underflow and EOF/Ctrl+C
    try:
        while True:
            print("\n------ LINKED LIST QUEUE MENU ------")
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
            except QueueUnderflowError as err:
                print(f"  Error: {err}")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    # Dispatch --demo mode or run self-check followed by interactive menu
    parser = argparse.ArgumentParser(description="Practical 1(d): Queue using a Linked List")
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
