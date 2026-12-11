"""
Practical 1: Circular Queue Implementation Using a Fixed Array

A queue follows FIFO (First In, First Out).
Front and Rear wrap around the array with modulo arithmetic so unused
slots at the start of the array can be reused after dequeue.

Example (capacity 5) after enqueue 10, 20, 30 then dequeue once:
    Front = 1, Rear = 2
    [None, 20, 30, None, None]
"""


class CircularQueue:
    """Circular queue built on a fixed-size Python list."""

    def __init__(self, capacity):
        """
        Create an empty circular queue.

        capacity: maximum number of elements the queue can hold
        """
        self.capacity = capacity
        # Pre-allocate fixed-size backing list; sentinel -1 marks an empty queue
        self.arr = [None] * capacity  # fixed-size array
        self.front = -1               # -1 means empty
        self.rear = -1
        self.count = 0

    def is_empty(self):
        """Return True if the queue has no elements."""
        return self.count == 0

    def is_full(self):
        """Return True if the queue has reached its capacity."""
        return self.count == self.capacity

    def size(self):
        """Return the current number of elements."""
        return self.count

    def enqueue(self, value):
        """
        Insert an element at the rear.
        Returns True on success, False on overflow.
        """
        # Reject insertion when all capacity slots are occupied (Overflow)
        if self.is_full():
            print(f"\n Overflow! Queue is full. Cannot enqueue {value}")
            return False

        # First insertion sets both front and rear to 0; otherwise rear wraps circularly
        if self.is_empty():
            self.front = 0
            self.rear = 0
        else:
            # Modulo arithmetic wraps rear back to index 0 after capacity - 1
            self.rear = (self.rear + 1) % self.capacity

        # Store value at rear and increment active element counter
        self.arr[self.rear] = value
        self.count += 1
        print(f"\n Successfully enqueued: {value}")
        self.display()
        return True

    def dequeue(self):
        """
        Remove and return the front element.
        Returns None on underflow (empty queue).
        """
        # Reject removal when queue has no elements (Underflow)
        if self.is_empty():
            print("\n Underflow! Queue is empty. Cannot dequeue.")
            return None

        # Read and clear the front slot before moving the front pointer
        value = self.arr[self.front]
        self.arr[self.front] = None

        # Reset pointers to -1 when removing the final element; else wrap front forward
        if self.count == 1:
            self.front = -1
            self.rear = -1
        else:
            # Advance front circularly so freed leading slots become reusable
            self.front = (self.front + 1) % self.capacity

        self.count -= 1
        print(f"\n Successfully dequeued: {value}")
        self.display()
        return value

    def peek(self):
        """
        Return the front element without removing it.
        Returns None if the queue is empty.
        """
        # Guard against reading front of an empty queue
        if self.is_empty():
            print("\n Underflow! Queue is empty. Nothing to peek.")
            return None

        print(f"\n Front element (peek): {self.arr[self.front]}")
        return self.arr[self.front]

    def get_elements(self):
        """Return queue elements in FIFO order (front to rear)."""
        if self.is_empty():
            return []

        # Traverse exactly count elements starting at front using modulo wrap-around
        elements = []
        index = self.front
        for _ in range(self.count):
            elements.append(self.arr[index])
            index = (index + 1) % self.capacity
        return elements

    def display(self):
        """
        Show the circular array slots, Front / Rear pointers, and FIFO order.
        """
        print("\n" + "=" * 50)
        print("     CIRCULAR QUEUE (Array, FIFO)")
        print("=" * 50)

        # Format every physical slot in the fixed array (empty slots shown as blanks)
        slot_parts = []
        for i in range(self.capacity):
            value = self.arr[i]
            shown = "  " if value is None else str(value)
            slot_parts.append(f"[{shown:^6}]")
        print("  Index : " + "  ".join(f"{i:^8}" for i in range(self.capacity)))
        print("  Array : " + "  ".join(slot_parts))

        # Align F / R pointer markers beneath the active front and rear indices
        marker = ["        "] * self.capacity
        if not self.is_empty():
            if self.front == self.rear:
                marker[self.front] = "  F / R "
            else:
                marker[self.front] = "    F   "
                marker[self.rear] = "    R   "
        print("          " + "  ".join(f"{m:^8}" for m in marker))

        print("-" * 50)
        # Show empty-state metadata or logical FIFO sequence
        if self.is_empty():
            print("  Queue (front → rear): empty")
            print("  Front : -1")
            print("  Rear  : -1")
            print("  Size  : 0")
        else:
            fifo = " → ".join(str(v) for v in self.get_elements())
            print(f"  Queue (front → rear): {fifo}")
            print(f"  Front : {self.front}")
            print(f"  Rear  : {self.rear}")
            print(f"  Size  : {self.size()} / {self.capacity}")
        print("=" * 50)


def get_capacity():
    """Ask the user for a valid positive queue capacity."""
    # Repeat prompt until user enters a strictly positive integer capacity
    while True:
        try:
            capacity = int(input("Enter queue capacity (positive integer): "))
            if capacity <= 0:
                print("Capacity must be greater than 0. Try again.")
                continue
            return capacity
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def show_menu():
    """Print the main menu options."""
    print("\n" + "-" * 40)
    print("      CIRCULAR QUEUE MENU")
    print("-" * 40)
    print("  1. Enqueue")
    print("  2. Dequeue")
    print("  3. Peek")
    print("  4. Display")
    print("  5. Size")
    print("  6. Exit")
    print("-" * 40)


def main():
    """Run the menu-driven circular queue program."""
    print("=" * 50)
    print("   CIRCULAR QUEUE USING ARRAY - PYTHON")
    print("=" * 50)

    # Create circular queue with user-chosen capacity before entering menu loop
    capacity = get_capacity()
    queue = CircularQueue(capacity)
    print(f"\nCircular queue created with capacity = {capacity}")
    print("FIFO: First In, First Out | Front & Rear wrap with modulo")

    # Interactive CLI dispatch loop for queue operations
    while True:
        show_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            # Reject empty input and coerce numeric strings to int when possible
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
            print(f"\n Current size: {queue.size()} / {queue.capacity}")
            print(f" is_empty : {queue.is_empty()}")
            print(f" is_full  : {queue.is_full()}")

        elif choice == "6":
            print("\n Exiting program. Goodbye!")
            break

        else:
            print("\n Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
