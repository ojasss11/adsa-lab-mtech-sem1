"""
Practical 1: Stack Implementation Using an Array

A stack follows LIFO (Last In, First Out).
This program uses a fixed-size Python list as the underlying array.

Students: run the unified GUI with  python practical1_gui.py
This module stays independently readable for viva (and still has a CLI main).
"""


class Stack:

    def __init__(self, capacity):
        """
        Create an empty stack.

        capacity: maximum number of elements the stack can hold
        """
        self.capacity = capacity
        # Pre-allocate fixed-size array; top = -1 denotes an empty stack
        self.arr = [None] * capacity  # fixed-size array
        self.top = -1                 # -1 means the stack is empty

    def is_empty(self):
        """Return True if the stack has no elements."""
        return self.top == -1

    def is_full(self):
        """Return True if the stack has reached its capacity."""
        # Full when top points to the final valid array slot (capacity - 1)
        return self.top == self.capacity - 1

    def size(self):
        """Return the current number of elements in the stack."""
        return self.top + 1

    def push(self, value):
        """
        Insert an element at the top of the stack.
        Returns True on success, False on overflow.
        """
        # Guard against Stack Overflow before advancing top
        if self.is_full():
            print("\n Overflow! Stack is full. Cannot push", value)
            return False

        # Increment top first so it points to the newly occupied slot
        self.top += 1
        self.arr[self.top] = value
        print(f"\n Successfully pushed: {value}")
        self.display()
        return True

    def pop(self):
        """
        Remove and return the top element.
        Returns None on underflow.
        """
        # Guard against Stack Underflow when stack is empty
        if self.is_empty():
            print("\n Underflow! Stack is empty. Cannot pop.")
            return None

        # Read top element, clear slot, and decrement top pointer
        value = self.arr[self.top]
        self.arr[self.top] = None  # clear the slot (optional, for clarity)
        self.top -= 1
        print(f"\n Successfully popped: {value}")
        self.display()
        return value

    def peek(self):
        """
        Return the top element without removing it.
        Returns None if the stack is empty.
        """
        # Guard against peeking an empty stack
        if self.is_empty():
            print("\n Stack is empty. Nothing to peek.")
            return None

        print(f"\n Top element (peek): {self.arr[self.top]}")
        return self.arr[self.top]

    def display(self):
        """
        Show the stack from top to bottom with a clean visual.
        Also prints the current top value.
        """
        print("\n" + "=" * 40)
        print("           STACK (Top -> Bottom)")
        print("=" * 40)

        # Short-circuit display when stack has no elements
        if self.is_empty():
            print("  (empty)")
            print("-" * 40)
            print("  Top value : None")
            print("  Size      : 0")
            print("=" * 40)
            return

        # Print from top index down to 0
        for i in range(self.top, -1, -1):
            marker = "  <-- TOP" if i == self.top else ""
            print(f"  | {str(self.arr[i]):^10} |{marker}")
            print("  +------------+")

        print("-" * 40)
        print(f"  Top value : {self.arr[self.top]}")
        print(f"  Size      : {self.size()} / {self.capacity}")
        print("=" * 40)


def get_capacity():
    """Ask the user for a valid positive stack capacity."""
    # Loop until user enters a positive integer capacity
    while True:
        try:
            capacity = int(input("Enter stack capacity (positive integer): "))
            if capacity <= 0:
                print("Capacity must be greater than 0. Try again.")
                continue
            return capacity
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def show_menu():
    """Print the main menu options."""
    print("\n" + "-" * 40)
    print("         STACK MENU")
    print("-" * 40)
    print("  1. Push")
    print("  2. Pop")
    print("  3. Peek")
    print("  4. Display")
    print("  5. Size")
    print("  6. Exit")
    print("-" * 40)


def main():
    """Run the menu-driven stack program."""
    print("=" * 40)
    print("   STACK USING ARRAY - PYTHON")
    print("=" * 40)

    # Initialize fixed-capacity array stack and start CLI menu loop
    capacity = get_capacity()
    stack = Stack(capacity)
    print(f"\nStack created with capacity = {capacity}")

    # Interactive CLI dispatch loop for stack operations
    while True:
        show_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            # Push
            value = input("Enter value to push: ").strip()
            if value == "":
                print("Empty value not allowed. Try again.")
            else:
                # Try to store as int if possible, else keep as string
                try:
                    value = int(value)
                except ValueError:
                    pass
                stack.push(value)

        elif choice == "2":
            # Pop
            stack.pop()

        elif choice == "3":
            # Peek
            stack.peek()

        elif choice == "4":
            # Display
            stack.display()

        elif choice == "5":
            # Size
            print(f"\n Current size: {stack.size()} / {stack.capacity}")
            print(f" is_empty : {stack.is_empty()}")
            print(f" is_full  : {stack.is_full()}")

        elif choice == "6":
            # Exit
            print("\n Exiting program. Goodbye!")
            break

        else:
            print("\n Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
