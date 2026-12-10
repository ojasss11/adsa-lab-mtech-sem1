# Practical 5: Min-Heap, Max-Heap, Binomial Heap, and Fibonacci Heap

| Script | Implements |
|---|---|
| `5a_min_heap.py` | Binary Min-Heap: array-backed `insert`, `get_min`, `extract_min`, `search`, display |
| `5b_max_heap.py` | Binary Max-Heap: array-backed `insert`, `get_max`, `extract_max`, `search`, display |
| `5c_binomial_heap.py` | Binomial Heap: `B_k` tree forest, `insert`, `union`, `get_min`, `extract_min`, `search`, display |
| `5d_fibonacci_heap.py` | Fibonacci Heap: circular doubly-linked roots, lazy `insert`, `union`, `get_min`, consolidated `extract_min`, `search` |

## Aim
To implement four priority-queue heap structures — **Binary Min-Heap**, **Binary Max-Heap**, **Binomial Heap**, and **Fibonacci Heap** — and compare their structural invariants, merge efficiency, and worst-case vs amortized time complexities.

---

## 1. Concept

### Binary Min-Heap and Max-Heap
A **Binary Heap** is a complete binary tree stored compactly in an array `A[0..n-1]`:
- For index $i$: parent is $\lfloor (i - 1) / 2 \rfloor$, left child is $2i + 1$, right child is $2i + 2$.
- **Min-Heap property**: `A[parent] <= A[child]` (minimum sits at `A[0]`).
- **Max-Heap property**: `A[parent] >= A[child]` (maximum sits at `A[0]`).

### Binomial Heap
A **Binomial Heap** is a forest of min-heap-ordered **Binomial Trees** $B_k$ ($k \ge 0$) stored in strictly increasing order of degree:
- $B_0$ is a single node; $B_k$ is formed by linking two $B_{k-1}$ trees (making one root the leftmost child of the other).
- $B_k$ has exactly **$2^k$ nodes**, height $k$, root degree $k$, and children of degrees $k-1, k-2, \dots, 0$.
- For $n$ elements, there is at most one $B_k$ per bit in the binary representation of $n$ (so at most $\lfloor \log_2 n \rfloor + 1$ root trees).

### Fibonacci Heap
A **Fibonacci Heap** relaxes Binomial Heap rigidity for $O(1)$ amortized insertion and merging:
- Trees are stored in a **circular doubly-linked root list** (and circular doubly-linked child lists), with a `min` pointer to the smallest root.
- **Lazy insertion / union**: `insert` and `union` simply splice nodes/lists into the root ring without linking equal-degree trees.
- **Degree consolidation**: only on `extract_min` are root trees of equal degree pairwise linked until every remaining root has a distinct degree.
- Using the potential function $\Phi(H) = t(H) + 2m(H)$ (trees + marked nodes), `insert`, `get_min`, `union`, and `decrease_key` achieve **$O(1)$ amortized time**, while `extract_min` takes **$O(\log n)$ amortized time**.

---

## 2. Algorithms

### Binary Min-Heap / Max-Heap: INSERT, EXTRACT, SEARCH
1. **INSERT(value)**: Append `value` at the end of `heap` (`index = n - 1`), then **sift-up** (`_heapify_up`): while `index > 0` and `heap[index]` violates the heap order against `heap[parent]`, swap them and move up.
2. **EXTRACT-MIN / EXTRACT-MAX**: Save `heap[0]`, pop the last element into `heap[0]`, and **sift-down** (`_heapify_down`): repeatedly swap `heap[index]` with its smallest (Min-Heap) or largest (Max-Heap) child until heap order holds.
3. **SEARCH(value)**: Linear scan over `heap` in $O(n)$ (heaps only guarantee parent-child ordering, not sibling/subtree BST ordering).

### Binomial Heap: UNION, INSERT, EXTRACT-MIN, SEARCH
1. **LINK(y, z)**: Make root `y` the leftmost child of root `z` (`y.parent = z`, `y.sibling = z.child`, `z.child = y`, `z.degree += 1`).
2. **UNION(H1, H2)**:
   - Merge the two root lists in non-decreasing order of `degree`.
   - Walk the merged list with `(prev, curr, next_node)`:
     - If `curr.degree != next_node.degree` or 3 consecutive roots share the same degree: advance pointers.
     - Else link the larger-key root under the smaller-key root (`LINK`).
3. **INSERT(key)**: Create a 1-node `BinomialHeap` and `UNION` it with `self`.
4. **EXTRACT-MIN()**:
   - Find and unlink `min_node` from the root list.
   - Reverse `min_node`'s child linked list (clearing `parent` pointers) so their degrees run in strictly increasing order $0, 1, \dots, k-1$, forming `child_heap`.
   - Update `self` via `self.union(child_heap)` and return `min_node.key`.
5. **SEARCH(key)**: Recursively check root trees; prune any subtree whose root key exceeds `key` (since all descendants are $\ge$ root key).

### Fibonacci Heap: INSERT, UNION, EXTRACT-MIN, CONSOLIDATE
1. **INSERT(key)**: Allocate node (`degree = 0`, `left = right = node`), splice next to `self.min`, update `self.min` if `key < self.min.key`, increment `self.n`.
2. **UNION(H1, H2)**: Concatenate the two circular doubly-linked root rings in $O(1)$ and pick the smaller `min` pointer.
3. **EXTRACT-MIN()**:
   - Let $z = \text{self.min}$. Promote every child of $z$ into the root ring (`parent = None`, `mark = False`).
   - Remove $z$ from the root ring and decrement `self.n`.
   - If the ring becomes empty, set `self.min = None`; otherwise set `self.min = z.right` and run **CONSOLIDATE()**.
4. **CONSOLIDATE()**:
   - Maintain `degree_table[d]` indexed by tree degree (size $O(\log_\phi n)$).
   - For each root `x` in the current root list: while `degree_table[x.degree]` is occupied by some `y`, swap so `x.key <= y.key`, link `y` under `x` (`x.degree += 1`), clear that slot, and repeat with the new degree.
   - Rebuild the circular root ring from non-empty slots in `degree_table` and reset `self.min` to the smallest root.

---

## 3. Complexity (with Amortized Bounds)

| Operation | Binary Min/Max Heap | Binomial Heap (worst-case) | Fibonacci Heap (amortized) | Fibonacci Heap (worst-case) |
|---|---|---|---|---|
| `get_min` / `get_max` | $O(1)$ | $O(\log n)$ ($O(1)$ if cached) | **$O(1)$** | $O(1)$ |
| `insert` | $O(\log n)$ | $O(\log n)$ ($O(1)$ amortized) | **$O(1)$** | $O(1)$ |
| `extract_min` / `max` | $O(\log n)$ | $O(\log n)$ | **$O(\log n)$** | $O(n)$ |
| `union` / `merge` | $O(n)$ | $O(\log n)$ | **$O(1)$** | $O(1)$ |
| `decrease_key` | $O(\log n)$ | $O(\log n)$ | **$O(1)$** | $O(n)$ |
| `search` | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ |
| Space | $O(n)$ (array) | $O(n)$ (linked trees) | $O(n)$ (doubly-linked) | $O(n)$ |

---

## 4. Four-Way Heap Comparison

| Aspect | Binary Min-Heap | Binary Max-Heap | Binomial Heap | Fibonacci Heap |
|---|---|---|---|---|
| Underlying layout | Contiguous array | Contiguous array | Forest of $B_k$ trees | Circular doubly-linked rings |
| Order invariant | Parent $\le$ children | Parent $\ge$ children | Parent $\le$ children ($B_k$) | Parent $\le$ children (arbitrary) |
| Trees in forest | 1 complete tree | 1 complete tree | At most $\lfloor \log_2 n \rfloor + 1$ | Arbitrary until `extract_min` |
| Merge two heaps | $O(n)$ rebuild | $O(n)$ rebuild | $O(\log n)$ | **$O(1)$** |
| Cache locality | **Excellent** (array) | **Excellent** (array) | Poor (pointer chasing) | Poor (4 pointers/node) |
| Best use case | General priority queues, heapsort | Top-$k$ / max priority queues | Mergeable priority queues | Theoretical Dijkstra / Prim speedups |

---

## 5. Dry Run

Input sequence: **`[20, 10, 30, 5, 40, 15]`**

- **Binary Min-Heap**:
  - Inserts yield array `[5, 10, 15, 20, 40, 30]` (`get_min() = 5`).
  - `extract_min()` returns `5`, moves `30` to root, sifts down → `[10, 20, 15, 30, 40]`.
- **Binary Max-Heap**:
  - Inserts yield array `[40, 30, 20, 5, 10, 15]` (`get_max() = 40`).
  - `extract_max()` returns `40`, moves `15` to root, sifts down → `[30, 15, 20, 5, 10]`.
- **Binomial Heap** ($6 = 2^2 + 2^1$):
  - After inserting all 6 keys, root list has **$B_1$** (`15 -> [40]`) and **$B_2$** (`5 -> [10 -> [20], 30]`).
  - `extract_min()` removes `5`, reverses its children (`30 (B0)`, `10 (B1)`), and unites with remaining `15 (B1)`: `10 (B1)` and `15 (B1)` link into `B2`, leaving **$B_0$** (`30`) and **$B_2$** (`10 -> [15 -> [40], 20]`).
- **Fibonacci Heap**:
  - Lazy inserts create 6 degree-0 roots in ring `5 15 40 30 20 10` (`min = 5`).
  - `extract_min()` removes `5` and consolidates the remaining 5 roots into unique-degree trees: **`10 (deg=0)`** and **`15 (deg=2)`** (children `40` and `20 -> 30`), setting `min = 10`.

---

## 6. Viva Questions

1. **Why is a Binary Heap stored in an array without child pointers, and what are the parent/child index formulas?**
   Because a Binary Heap is always a complete binary tree (all levels filled except possibly the last, left-to-right), there are no gaps in the array: for 0-based index $i$, parent is `(i - 1) // 2`, left child is `2*i + 1`, right child is `2*i + 2`.
2. **Why is searching an arbitrary key $O(n)$ in all four heaps?**
   Heaps only enforce vertical parent-child ordering, not left-to-right BST ordering, so a key smaller/larger than a sibling could reside in multiple branches.
3. **How many trees are in a Binomial Heap with $n = 13$ elements, and what are their degrees?**
   Since $13 = 1101_2 = 8 + 4 + 1$, there are **3** trees: $B_0$ ($1$ node), $B_2$ ($4$ nodes), and $B_3$ ($8$ nodes).
4. **Why do we reverse `min_node`'s child list during Binomial Heap `extract_min`?**
   In $B_k$, `min_node.child` points to children in decreasing degree order ($k-1, k-2, \dots, 0$). Reversing the sibling pointers puts them into strictly increasing degree order ($0, 1, \dots, k-1$) as required by `merge_root_lists` and `union`.
5. **Why does Fibonacci Heap `insert` run in $O(1)$ while Binomial Heap `insert` takes $O(\log n)$ worst-case?**
   Binomial Heap `insert` eagerly merges equal-degree trees immediately (up to $\lfloor \log_2 n \rfloor$ carry links), whereas Fibonacci Heap `insert` lazily appends to the root list in $O(1)$ and defers degree consolidation until `extract_min`.
6. **Why does consolidation in Fibonacci Heap `extract_min` guarantee at most $O(\log n)$ root trees afterward?**
   Consolidation links equal-degree roots until every root has a unique degree. Because the minimum size of a Fibonacci tree of degree $k$ grows at least as $F_{k+2} \ge \phi^k$, the maximum degree is $\lfloor \log_\phi n \rfloor = O(\log n)$, bounding the number of roots.
