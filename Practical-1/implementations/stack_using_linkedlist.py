"""
Practical 1: Stack Implementation Using a Singly Linked List

A stack follows LIFO (Last In, First Out).
The top of the stack is always the head of the linked list,
so push and pop both work in O(1) time.

Horizontal visualization example:
    Top
     ↓
    [30] -> [20] -> [10] -> None

Students: run the unified GUI with  python practical1_gui.py
This module stays independently readable for viva (and still has a CLI main).
"""


class Node:
    """One node in the singly linked list (holds data + link to next)."""

    def __init__(self, data):
        self.data = data
        self.next = None  # points to the node below this one on the stack


class Stack:
    """Stack built on a singly linked list."""

    def __init__(self):
        """Create an empty stack (top is None)."""
        self.top = None  # head of the list = top of the stack
        self.count = 0   # number of elements currently in the stack

    def is_empty(self):
        """Return True if the stack has no elements."""
        return self.top is None

    def size(self):
        """Return the current number of elements in the stack."""
        return self.count

    def push(self, value):
        """
        Insert an element at the top of the stack.
        New node becomes the new head (top).
        """
        # Prepend new node at head so push executes in O(1) time
        new_node = Node(value)
        new_node.next = self.top  # link new node to current top
        self.top = new_node       # update top to the new node
        self.count += 1

        print(f"\nSuccessfully pushed: {value}")
        self.display()

    def pop(self):
        """
        Remove and return the top element.
        Returns None on underflow (empty stack).
        """
        # Guard against Stack Underflow when top is None
        if self.is_empty():
            print("\nUnderflow! Stack is empty. Cannot pop.")
            return None

        # Pop by reading head payload and advancing top to the next node
        value = self.top.data
        self.top = self.top.next  # move top to the next node
        self.count -= 1

        print(f"\nSuccessfully popped: {value}")
        self.display()
        return value

    def peek(self):
        """
        Return the top element without removing it.
        Returns None if the stack is empty.
        """
        # Guard against peeking an empty stack
        if self.is_empty():
            print("\nUnderflow! Stack is empty. Nothing to peek.")
            return None

        print(f"\nTop element (peek): {self.top.data}")
        return self.top.data

    def display(self):
        """
        Show the stack as a horizontal linked list from top to bottom.

        Example (after pushing 10, then 20, then 30):
            Top
             ↓
            [30] -> [20] -> [10] -> None
        """
        print("\n" + "=" * 50)
        print("        STACK USING SINGLY LINKED LIST")
        print("=" * 50)

        # Short-circuit display when stack has no nodes
        if self.is_empty():
            print("  Top")
            print("   ↓")
            print("  None")
            print("  (empty)")
            print("-" * 50)
            print("  Top value : None")
            print("  Size      : 0")
            print("=" * 50)
            return

        # Build the node chain: [a] -> [b] -> ... -> None
        parts = []
        current = self.top
        while current is not None:
            parts.append(f"[{current.data}]")
            current = current.next
        parts.append("None")

        print("  Top")
        print("   ↓")
        print("  " + " -> ".join(parts))
        print("-" * 50)
        print(f"  Top value : {self.top.data}")
        print(f"  Size      : {self.size()}")
        print("=" * 50)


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
    print("  6. is_empty")
    print("  7. Exit")
    print("-" * 40)


def main():
    """Run the menu-driven stack program."""
    print("=" * 50)
    print("  STACK USING SINGLY LINKED LIST - PYTHON")
    print("=" * 50)
    print("\nStack created (grows dynamically — no fixed capacity).")
    print("LIFO: Last In, First Out | Top = head of the list")

    # Create unbounded linked stack and run interactive menu loop
    stack = Stack()

    while True:
        show_menu()
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            # Push
            value = input("Enter value to push: ").strip()
            if value == "":
                print("Empty value not allowed. Try again.")
            else:
                # Store as int when possible, otherwise keep as string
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
            print(f"\nCurrent size : {stack.size()}")

        elif choice == "6":
            # is_empty
            print(f"\nis_empty : {stack.is_empty()}")

        elif choice == "7":
            # Exit
            print("\nExiting program. Goodbye!")
            break

        else:
            print("\nInvalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
