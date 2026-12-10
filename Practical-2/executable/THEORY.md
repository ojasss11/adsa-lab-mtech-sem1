# Practical 2: Binary Search Tree and Threaded Binary Search Tree

| Script | Implements |
|---|---|
| `2a_binary_search_tree.py` | BST: insert, search, delete (3 cases), min/max, height, inorder/preorder/postorder |
| `2b_threaded_binary_search_tree.py` | Right-threaded BST: insert, search, stackless inorder traversal |

## Aim
To implement a Binary Search Tree with insertion, searching, deletion and traversals, and a Threaded Binary Search Tree that performs inorder traversal without recursion or a stack.

---

## 1. Concept

### Binary Search Tree (BST)
A binary tree in which, for every node:
- all keys in the **left subtree are smaller** than the node's key,
- all keys in the **right subtree are larger** than the node's key,
- both subtrees are themselves BSTs.

Consequences:
- An **inorder traversal (Left, Root, Right) produces keys in sorted order**.
- Search, insert and delete follow one root-to-leaf path, so they cost **O(h)**, where h is the height.
- h is about log₂ n for a balanced tree, but becomes **n for a skewed tree** (for example when keys are inserted in sorted order).
- Duplicates are usually rejected, or kept as a count in the node, to preserve the strict ordering.

### Threaded Binary Tree
In a binary tree with n nodes there are **n + 1 NULL links**. A threaded tree reuses them:
- A **right thread** in an empty right pointer stores the node's **inorder successor**.
- A **left thread** in an empty left pointer stores the node's **inorder predecessor**.
- A flag bit per pointer (`right_thread`) tells a **thread** apart from a **real child**.

Types:
- **Single (right) threaded**: only right threads (implemented here).
- **Double threaded**: both left and right threads.

Benefit: **inorder traversal needs no recursion and no stack**. It uses O(1) extra space, and the successor is found by following a thread.

---

## 2. Algorithms

### BST: INSERT(root, key)
1. If root is NULL, create a new node with key and return it.
2. If key < root.key, set root.left = INSERT(root.left, key).
3. Else if key > root.key, set root.right = INSERT(root.right, key).
4. Else the key is a duplicate: ignore it.
5. Return root.

### BST: SEARCH(root, key)
1. Set node = root.
2. While node is not NULL:
   1. If key == node.key, return FOUND.
   2. If key < node.key, set node = node.left; otherwise set node = node.right.
3. Return NOT FOUND.

### BST: DELETE(root, key)
1. If root is NULL, return NULL (key not found).
2. If key < root.key, set root.left = DELETE(root.left, key).
3. Else if key > root.key, set root.right = DELETE(root.right, key).
4. Else (node found):
   1. **Leaf (no child)**: return NULL.
   2. **One child**: return that child, which replaces the node.
   3. **Two children**: find the inorder successor S (the leftmost node of the right subtree), copy S.key into root, then set root.right = DELETE(root.right, S.key).
5. Return root.

### BST: Traversals
- **Inorder**: Left, Root, Right (sorted output).
- **Preorder**: Root, Left, Right (useful for copying a tree).
- **Postorder**: Left, Right, Root (useful for deleting a tree).

### Threaded BST: INSERT(key)
1. Create node N with left = NULL, right = NULL, right_thread = false.
2. If the tree is empty, make N the root and stop.
3. Set cur = root, then repeat:
   1. If key == cur.key, it is a duplicate: stop.
   2. If key < cur.key:
      - If cur.left is NULL: set N.right = cur and N.right_thread = true (the successor is the parent), set cur.left = N, and stop.
      - Otherwise set cur = cur.left.
   3. If key > cur.key:
      - If cur.right_thread is true or cur.right is NULL: set N.right = cur.right and N.right_thread = cur.right_thread (N inherits the parent's thread), then set cur.right = N and cur.right_thread = false, and stop.
      - Otherwise set cur = cur.right.

### Threaded BST: INORDER (no recursion, no stack)
1. Set cur = leftmost node of root.
2. While cur is not NULL:
   1. Visit cur.
   2. If cur.right_thread is true, set cur = cur.right (follow the thread to the successor).
   3. Otherwise set cur = leftmost node of cur.right.

---

## 3. Complexity

| Operation | BST (average) | BST (worst, skewed) | Threaded BST |
|---|---|---|---|
| Search | O(log n) | O(n) | O(log n) avg / O(n) worst |
| Insert | O(log n) | O(n) | O(log n) avg / O(n) worst |
| Delete | O(log n) | O(n) | O(log n) avg / O(n) worst (more pointer fixing) |
| Inorder traversal time | O(n) | O(n) | O(n) |
| Inorder extra space | O(h) recursion stack | O(n) stack | **O(1)** |
| Find inorder successor | O(h) | O(n) | **O(1)** via a thread, else O(h) |
| Node storage | O(n) | O(n) | O(n) + 1 flag bit per thread |

---

## 4. BST vs Threaded BST

| Aspect | BST | Threaded BST |
|---|---|---|
| NULL pointers | n + 1 wasted NULL links | NULL links reused as threads |
| Inorder traversal | Recursion or explicit stack, O(h) space | Iterative, O(1) extra space |
| Successor lookup | Climb back via the stack or parent pointers | Direct through a thread |
| Extra fields | None | Thread flag per pointer |
| Insert / delete logic | Simple | More complex (threads must be maintained) |
| Stack overflow risk on deep trees | Yes (recursive traversal) | No |
| Best use | General searching and dynamic sets | Frequent inorder traversal or successor queries |

---

## 5. Dry Run

### BST: insert 50, 30, 70, 20, 40, 60, 80
```
              50
           /      \
         30        70
        /  \      /  \
      20    40  60    80
```
- Inorder: 20 30 40 50 60 70 80
- Preorder: 50 30 20 40 70 60 80
- Postorder: 20 40 30 60 80 70 50

**Delete cases on this tree:**

| Delete | Case | Action | Inorder after |
|---|---|---|---|
| 20 | Leaf | 30.left = NULL | 30 40 50 60 70 80 |
| 30 (after 20 is gone) | One child (40) | 40 replaces 30 | 40 50 60 70 80 |
| 50 (on the original tree) | Two children | Successor 60 copied into root; old 60 (a leaf) removed | 20 30 40 60 70 80 |

### Threaded BST: same keys
Threads (empty right pointer → inorder successor): **20 → 30, 40 → 50, 60 → 70**. Node 80 is the maximum, so its right pointer is NULL.

| Step | cur | Visit | Next move |
|---|---|---|---|
| 1 | 20 (leftmost) | 20 | thread → 30 |
| 2 | 30 | 30 | real right child → leftmost(40) = 40 |
| 3 | 40 | 40 | thread → 50 |
| 4 | 50 | 50 | real right child → leftmost(70) = 60 |
| 5 | 60 | 60 | thread → 70 |
| 6 | 70 | 70 | real right child → leftmost(80) = 80 |
| 7 | 80 | 80 | right is NULL → stop |

Output: **20 30 40 50 60 70 80**, with no recursion and no stack.

---

## 6. Viva Questions

1. **What is the BST property, and what does an inorder traversal of a BST give?**
   Left subtree < node < right subtree, at every node. Inorder traversal therefore outputs the keys in ascending order.
2. **Why is the worst case of BST search O(n)?**
   If keys are inserted in sorted order, the tree degenerates into a linked list of height n. Self-balancing trees (AVL, Red-Black) keep the height at O(log n).
3. **How do you delete a node with two children?**
   Replace its key with the inorder successor (minimum of the right subtree) or the inorder predecessor (maximum of the left subtree), then delete that node. It has at most one child, so the deletion reduces to an easier case.
4. **What is a threaded binary tree, and why is it used?**
   A binary tree whose NULL pointers are replaced by threads to the inorder successor or predecessor. It allows inorder traversal and successor lookup without recursion or a stack, using O(1) extra space.
5. **How does a threaded tree tell a thread from a child pointer?**
   Each node stores a boolean flag (`right_thread` / `left_thread`). If the flag is true, the pointer is a thread; otherwise it is a real child link.
6. **How many NULL pointers does a binary tree with n nodes have, and which ones stay NULL in a right-threaded BST?**
   n + 1. In a right-threaded BST every empty right pointer becomes a thread except the one in the **largest node**, which has no successor. Empty left pointers stay NULL because only right threads are used.
