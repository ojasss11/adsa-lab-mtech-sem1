"""
Practical 1: Queue Implementation Using a Singly Linked List

A queue follows FIFO (First In, First Out).
Enqueue adds at the rear; dequeue removes from the front.
Both pointers are stored, so enqueue and dequeue run in O(1) time.

Horizontal visualization example:
    Front                         Rear
      ↓                             ↓
    [10] -> [20] -> [30] -> None
"""


class Node:
    """One node in the singly linked list (holds data + link to next)."""

    def __init__(self, data):
        # Store node payload and initialize forward link to None
        self.data = data
        self.next = None


class Queue:
    """Queue built on a singly linked list with front and rear pointers."""

    def __init__(self):
        """Create an empty queue (front and rear are None)."""
        # Empty queue invariant: front is None, rear is None, and count is 0
        self.front = None
        self.rear = None
        self.count = 0

    def is_empty(self):
        """Return True if the queue has no elements."""
        return self.front is None

    def size(self):
        """Return the current number of elements in the queue."""
        return self.count

    def enqueue(self, value):
        """
        Insert an element at the rear of the queue.
        New node becomes the new rear.
        """
        # Allocate node; empty queue sets both pointers, else link after rear in O(1)
        new_node = Node(value)
        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.count += 1

        print(f"\nSuccessfully enqueued: {value}")
        self.display()

    def dequeue(self):
        """
        Remove and return the front element.
        Returns None on underflow (empty queue).
        """
        # Guard against underflow when dequeuing from an empty queue
        if self.is_empty():
            print("\nUnderflow! Queue is empty. Cannot dequeue.")
            return None

        # Advance front pointer to the next node and decrement size
        value = self.front.data
        self.front = self.front.next
        self.count -= 1
        # Keep rear consistent by clearing it when the final node is removed
        if self.front is None:
            self.rear = None  # last element removed

        print(f"\nSuccessfully dequeued: {value}")
        self.display()
        return value

    def peek(self):
        """
        Return the front element without removing it.
        Returns None if the queue is empty.
        """
        # Guard against peeking an empty queue
        if self.is_empty():
            print("\nUnderflow! Queue is empty. Nothing to peek.")
            return None

        print(f"\nFront element (peek): {self.front.data}")
        return self.front.data

    def display(self):
        """
        Show the queue as a horizontal linked list from front to rear.

        Example (after enqueue 10, then 20, then 30):
            Front                         Rear
              ↓                             ↓
            [10] -> [20] -> [30] -> None
        """
        print("\n" + "=" * 50)
        print("        QUEUE USING SINGLY LINKED LIST")
        print("=" * 50)

        # Handle empty-queue rendering before traversing linked nodes
        if self.is_empty():
            print("  Front")
            print("    ↓")
            print("  None")
            print("  (empty)")
            print("-" * 50)
            print("  Front value : None")
            print("  Rear value  : None")
            print("  Size        : 0")
            print("=" * 50)
            return

        # Traverse linked nodes from front to None to build FIFO chain display
        parts = []
        current = self.front
        while current is not None:
            parts.append(f"[{current.data}]")
            current = current.next
        parts.append("None")

        # Align Front and Rear labels above the single-node or multi-node chain
        if self.count == 1:
            print("  Front / Rear")
            print("       ↓")
        else:
            gap = 8 * (self.count - 1)
            print("  Front" + " " * (gap - 2) + "Rear")
            print("    ↓" + " " * gap + "↓")
        print("  " + " -> ".join(parts))
        print("-" * 50)
        print(f"  Front value : {self.front.data}")
        print(f"  Rear value  : {self.rear.data}")
        print(f"  Size        : {self.size()}")
        print("=" * 50)


def show_menu():
    """Print the main menu options."""
    print("\n" + "-" * 40)
    print("         QUEUE MENU")
    print("-" * 40)
    print("  1. Enqueue")
    print("  2. Dequeue")
    print("  3. Peek")
    print("  4. Display")
    print("  5. Size")
    print("  6. is_empty")
    print("  7. Exit")
    print("-" * 40)


def main():
    """Run the menu-driven linked-list queue program."""
    print("=" * 50)
    print("  QUEUE USING SINGLY LINKED LIST - PYTHON")
    print("=" * 50)
    print("\nQueue created (grows dynamically — no fixed capacity).")
    print("FIFO: First In, First Out | Front = head, Rear = tail")

    # Instantiate unbounded linked-list queue and run CLI menu loop
    queue = Queue()

    while True:
        show_menu()
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            # Validate non-empty input and store integers as int when possible
            value = input("Enter value to enqueue: ").strip()
            if value == "":
                print("Empty value not allowed. Try again.")
            else:
                try:
                    value = int(value)
                except ValueError:
                    pass
                queue.enqueue(value)

        elif choice == "2":
            queue.dequeue()

        elif choice == "3":
            queue.peek()

        elif choice == "4":
            queue.display()

        elif choice == "5":
            print(f"\nCurrent size : {queue.size()}")

        elif choice == "6":
            print(f"\nis_empty : {queue.is_empty()}")

        elif choice == "7":
            print("\nExiting program. Goodbye!")
            break

        else:
            print("\nInvalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
