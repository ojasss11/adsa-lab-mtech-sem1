# Practical 1: Stacks and Queues (Quick Revision)

**Aim:** To implement stacks and queues using arrays and linked lists, handling overflow and underflow conditions.

| Notebook | Structure | Backing store |
|---|---|---|
| `1a_stack_array.ipynb` | Stack (LIFO) | Fixed array + `top` index |
| `1b_stack_linked_list.ipynb` | Stack (LIFO) | Singly linked list, head = top |
| `1c_circular_queue_array.ipynb` | Queue (FIFO) | Circular array + `front`, `rear`, `count` |
| `1d_queue_linked_list.ipynb` | Queue (FIFO) | Singly linked list + `front`, `rear` pointers |

---

## 1. Core definitions

- **Stack**: linear structure, **LIFO** (Last-In, First-Out). Insert and delete at one end, the **top**.
- **Queue**: linear structure, **FIFO** (First-In, First-Out). Insert at the **rear**, delete at the **front**.
- **Overflow**: inserting into a full fixed-size structure (array versions only).
- **Underflow**: deleting from or peeking an empty structure (all versions).

## 2. Key conditions (memorise)

| Structure | Initial state | Empty when | Full when |
|---|---|---|---|
| Array stack | `top = -1` | `top == -1` | `top == capacity - 1` |
| Linked stack | `top = None` | `top == None` | never (limited only by memory) |
| Circular queue | `front = 0, rear = -1, count = 0` | `count == 0` | `count == capacity` |
| Linked queue | `front = rear = None` | `front == None` | never (limited only by memory) |

**Circular index formula:** `next = (index + 1) % capacity`, used for both `rear` (enqueue) and `front` (dequeue).

## 3. Algorithms in one line each

| Operation | Array stack | Linked stack | Circular queue | Linked queue |
|---|---|---|---|---|
| Insert | full? Overflow; `top++`; `data[top] = x` | `node.next = top`; `top = node` | full? Overflow; `rear = (rear+1) % cap`; `data[rear] = x`; `count++` | empty? `front = rear = node`; else `rear.next = node`; `rear = node` |
| Delete | empty? Underflow; `x = data[top]`; `top--` | empty? Underflow; `x = top.data`; `top = top.next` | empty? Underflow; `x = data[front]`; `front = (front+1) % cap`; `count--` | empty? Underflow; `x = front.data`; `front = front.next`; if `front == None` then `rear = None` |
| Peek | `data[top]` | `top.data` | `data[front]` | `front.data` |

## 4. Complexity comparison

| | Array stack | Linked stack | Circular queue | Linked queue |
|---|---|---|---|---|
| Insert | O(1) | O(1) | O(1) | O(1) |
| Delete | O(1) | O(1) | O(1) | O(1) |
| Peek | O(1) | O(1) | O(1) | O(1) |
| Space | O(capacity), fixed | O(n) + pointer per node | O(capacity), fixed | O(n) + pointer per node |
| Overflow possible? | Yes | No | Yes | No |
| Memory locality | Contiguous (cache-friendly) | Scattered | Contiguous | Scattered |

## 5. Array versus linked list (exam answer)

- **Array**: fixed size, no pointer overhead, contiguous memory (faster access, better cache use). Can overflow and waste unused space.
- **Linked list**: dynamic size, never overflows logically. Uses extra memory per node for `next` and gives poorer cache locality.
- Choose an **array** when the maximum size is known; choose a **linked list** when the size is unpredictable.

## 6. Why a circular queue?

In a linear array queue, `front` only moves forward, so freed cells at the start are wasted. This is **false overflow**: the queue reports full while empty cells exist. A circular queue wraps indices with `% capacity`, so every cell is reused with O(1) operations and no shifting.
Alternative full test without `count`: keep one slot empty and treat `(rear + 1) % capacity == front` as full.

## 7. Applications

- **Stack**: function calls and recursion, infix-to-postfix conversion and evaluation, balanced parentheses, undo/redo, DFS, backtracking, browser back button.
- **Queue**: CPU and job scheduling (round robin), BFS, printer spooling, I/O and keyboard buffers (ring buffers), web-server request handling.

## 8. Top viva questions

1. **What is the difference between a stack and a queue?** A stack is LIFO with one end (top); a queue is FIFO with two ends (front and rear).
2. **Why is `top` initialised to -1?** The first push makes it 0, the first valid index.
3. **Can a linked stack or queue overflow?** Not logically. It fails only when system memory is exhausted.
4. **Why keep a `rear` pointer in a linked queue?** It makes enqueue O(1) instead of an O(n) walk to the tail.
5. **Why reset `rear = None` after the last dequeue?** Otherwise `rear` still refers to the removed node.
6. **Why is `list.pop(0)` a poor queue?** It is O(n) because every element shifts left. Use a circular array, a linked list or `collections.deque`.
7. **How does a circular queue tell full from empty?** With a `count` variable, or by sacrificing one slot.
8. **Which structure does recursion use internally?** The call stack (LIFO).
