# Practical 4: B-Tree and B+ Tree

| Script | Implements |
|---|---|
| `4a_b_tree.py` | B-Tree (minimum degree $t \ge 2$): search, pre-emptive split & insert, inorder traversal, display |
| `4b_b_plus_tree.py` | B+ Tree (order $m \ge 3$): search, leaf/internal split & insert, linked-leaf scan, display |

## Aim
To implement multi-way balanced search trees — a **B-Tree** and a **B+ Tree** — supporting insertion with node splitting, searching, and sorted/leaf traversals optimized for block-oriented storage and database indexing.

---

## 1. Concept

### Why Multi-Way Balanced Trees?
Binary balanced trees (AVL, Red-Black) store one key per node and grow to height $O(\log_2 n)$, requiring many disk/page reads for large datasets. **B-Trees** and **B+ Trees** pack many keys per node (matching a disk block or cache line) to achieve a high branching factor and shallow height $O(\log_t n)$.

### B-Tree (Minimum Degree $t \ge 2$)
1. Every node stores sorted keys $k_1 \le k_2 \le \dots \le k_m$ and (if internal) $m + 1$ child pointers.
2. **Key count bounds**: every non-root node has at least $t - 1$ keys (at least $t$ children if internal) and at most $2t - 1$ keys (at most $2t$ children). The root has at least $1$ key when non-empty.
3. **Data placement**: keys/records can reside in both **internal nodes and leaf nodes**.
4. **Equal depth**: all leaf nodes lie at the exact same depth.

### B+ Tree (Order $m \ge 3$)
1. Internal nodes store **routing separator keys** only (at most $m - 1$ keys and $m$ children), maximizing branching factor.
2. **All actual keys/records reside in the leaves** (each holding at most $m - 1$ keys).
3. All leaf nodes sit at the same depth and are **linked sequentially** (`leaf.next`) in sorted order, enabling fast range queries without revisiting internal nodes.

---

## 2. Algorithms

### B-Tree: SEARCH(node, key)
1. Find the smallest index $i$ such that $\text{key} \le \text{node.keys}[i]$ (or $i = |\text{node.keys}|$).
2. If $i < |\text{node.keys}|$ and $\text{node.keys}[i] == \text{key}$, return `node`.
3. If `node.leaf` is true, return `None` (not found).
4. Otherwise recurse on `SEARCH(node.children[i], key)`.

### B-Tree: SPLIT-CHILD(parent, i) and INSERT(key)
1. **SPLIT-CHILD(parent, i)** splits full child $y = \text{parent.children}[i]$ ($2t - 1$ keys):
   - Move the median key $y.\text{keys}[t - 1]$ **up** into `parent.keys[i]`.
   - Left child keeps $y.\text{keys}[0 \dots t-2]$ (and first $t$ children if internal).
   - New right child gets $y.\text{keys}[t \dots 2t-2]$ (and remaining $t$ children if internal).
2. **INSERT(key)** uses **pre-emptive (top-down) splitting**:
   - If `root` is full ($2t - 1$ keys), allocate a new root, attach old root as child 0, and call `SPLIT-CHILD(new_root, 0)`.
   - Descend via `INSERT-NON-FULL(node, key)`: if `node` is a leaf, insert `key` in sorted order; if internal, locate target child $c_i$, split $c_i$ first if it has $2t - 1$ keys (advancing $i$ if $\text{key} > \text{node.keys}[i]$), then recurse into $c_i$.

### B-Tree: INORDER(node)
For each key $k_i$ in `node.keys`: recursively visit `node.children[i]` (if internal), append $k_i$, then visit `node.children[-1]` (if internal).

### B+ Tree: SEARCH(key) and LEAF-TRAVERSAL
1. **SEARCH(key)**: Start at `root`. While not at a leaf, advance $i$ while $\text{key} \ge \text{node.keys}[i]$ and move to `node.children[i]`. At the leaf, return `key in node.keys`.
2. **LEAF-TRAVERSAL**: Follow `children[0]` down to the leftmost leaf, then follow `node.next` pointers until `None` to scan all sorted keys in $O(n)$ without recursion.

### B+ Tree: SPLIT-CHILD(parent, index) and INSERT(key)
1. If `search(key)` is true, return `False` (duplicate rejected).
2. If `root` has `order - 1` keys, create a new root and call `SPLIT-CHILD(new_root, 0)`, then `INSERT-NON-FULL`.
3. **SPLIT-CHILD(parent, index)** on full child (`order - 1` keys, `mid = len(keys) // 2`):
   - **Leaf split**: move `keys[mid:]` to `new_child`, keep `keys[:mid]` in `child`, splice `new_child` into the `next` linked list, and **copy** `new_child.keys[0]` up to `parent.keys[index]`.
   - **Internal split**: **promote** `keys[mid]` up to `parent.keys[index]` (not retained in children), keep `keys[:mid]` and `children[:mid + 1]` in `child`, move `keys[mid + 1:]` and `children[mid + 1:]` to `new_child`.
4. **INSERT-NON-FULL(node, key)**: At a leaf, insert and sort; at an internal node, locate child $i$ (`key >= node.keys[i]` advances $i$), split child $i$ first if full, and recurse.

---

## 3. Complexity

| Operation | B-Tree (min degree $t$) | B+ Tree (order $m$) |
|---|---|---|
| Search | $O(t \log_t n)$ = $O(\log n)$ | $O(m \log_m n)$ = $O(\log n)$ |
| Insert | $O(t \log_t n)$ = $O(\log n)$ | $O(m \log_m n)$ = $O(\log n)$ |
| Full sorted scan | $O(n)$ (recursive tree walk) | $O(n)$ (sequential `next` leaf scan) |
| Range query $[L, R]$ | $O(\log_t n + k)$ (tree backtrack) | $O(\log_m n + k)$ (descend once + scan leaves) |
| Height | $O(\log_t n)$ | $O(\log_m n)$ |
| Space | $O(n)$ | $O(n)$ (+ leaf `next` pointers & separator copies) |

---

## 4. B-Tree vs B+ Tree

| Aspect | B-Tree | B+ Tree |
|---|---|---|
| Where keys/data live | Both internal nodes and leaves | **Leaves only** (internal nodes hold separators) |
| Search termination | May stop early at an internal node | Always descends to a leaf (uniform lookup time) |
| Leaf linkage | No links between leaves | Leaves form a **linked list** (`next`) |
| Range / sequential scan | Requires recursive inorder traversal | Fast linear scan along leaf chain |
| Fan-out (branching) | Lower (internal nodes store records) | **Higher** (internal nodes pack more routing keys) |
| Typical use | File systems, general balanced storage | **Database indexes** (InnoDB/MySQL, PostgreSQL, SQLite) |

---

## 5. Dry Run

### B-Tree ($t = 2$, max keys per node $= 3$)
Insert **`[10, 20, 5, 6, 12, 30, 7, 17]`**:
1. Insert `10, 20, 5` → root leaf `[5, 10, 20]` (now full with $2t - 1 = 3$ keys).
2. Insert `6` → pre-emptive root split around median `10`: root `[10]` with leaves `[5]` and `[20]`; `6` goes into left leaf `[5, 6]`.
3. Insert `12, 30` → go into right leaf `[12, 20, 30]` (now full).
4. Insert `7` → goes into left leaf `[5, 6, 7]` (now full).
5. Insert `17` → descending right child `[12, 20, 30]` is full, so split around median `20` into `[12]` and `[30]`, root becomes `[10, 20]`; `17` enters middle leaf `[12, 17]`.

Final B-Tree:
```text
[10, 20]
    [5, 6, 7]
    [12, 17]
    [30]
```
- Inorder: `[5, 6, 7, 10, 12, 17, 20, 30]`

### B+ Tree ($\text{order } m = 4$, max keys per node $= 3$)
Insert **`[10, 20, 5, 6, 12, 30, 7, 17, 25, 40]`**:
1. `10, 20, 5` fill the root leaf `[5, 10, 20]`.
2. `6` triggers leaf split (`mid = 1`): `[5]` and `[10, 20]`, separator `10` copied to root `[10]`; `6` enters `[5, 6]`.
3. `12` fills `[10, 12, 20]`; `30` splits it (`mid = 1`) into `[10]` and `[12, 20]` (root `[10, 12]`) and enters `[12, 20, 30]`. `7` fills `[5, 6, 7]`.
4. `17` splits `[12, 20, 30]` (`mid = 1`) into `[12]` and `[20, 30]`, root becomes `[10, 12, 20]`, and `17` enters `[12, 17]`.
5. `25` finds root `[10, 12, 20]` full → internal split at `mid = 1` (`12`) creates new root `[12]` with internal children `[10]` and `[20]`; `25` enters `[20, 25, 30]` (full).
6. `40` splits `[20, 25, 30]` (`mid = 1`) into `[20]` and `[25, 30]`, internal node becomes `[20, 25]`, and `40` enters `[25, 30, 40]`.

Final B+ Tree:
```text
Internal [12]
    Internal [10]
        Leaf [5, 6, 7]
        Leaf [10]
    Internal [20, 25]
        Leaf [12, 17]
        Leaf [20]
        Leaf [25, 30, 40]
```
- Leaf chain: `[5, 6, 7] -> [10] -> [12, 17] -> [20] -> [25, 30, 40] -> None`

---

## 6. Viva Questions

1. **Why are B-Trees and B+ Trees preferred over AVL/Red-Black trees for databases and file systems?**
   They store many keys per node (high fan-out), reducing tree height to $O(\log_t n)$ so each lookup touches only a few disk pages instead of dozens of random memory/disk accesses.
2. **In a B-Tree of minimum degree $t$, what are the minimum and maximum keys in a non-root node?**
   At least $t - 1$ keys and at most $2t - 1$ keys (and between $t$ and $2t$ children if internal).
3. **Why does our B-Tree `insert` split full nodes on the way down (pre-emptive splitting)?**
   Splitting a full child before descending guarantees its parent always has room to absorb a promoted key, completing insertion in a single downward pass without backtracking upward.
4. **What is the key difference between splitting a leaf and splitting an internal node in a B+ Tree?**
   In a **leaf split**, the separator key (`new_child.keys[0]`) is **copied** up to the parent so every key remains in the leaves. In an **internal split**, the middle key is **moved/promoted** up without duplication.
5. **Why are B+ Trees much faster than B-Trees for range queries like `SELECT ... WHERE id BETWEEN 10 AND 50`?**
   A B+ Tree descends once to the leaf containing the lower bound and follows `next` pointers sequentially across leaves, whereas a B-Tree must backtrack up and down internal nodes.
6. **What happens to internal node fan-out in a B+ Tree compared to a B-Tree of the same block size?**
   B+ Tree internal nodes store only keys and child pointers (no data records/payloads), so more keys fit per block, giving higher fan-out and an even shorter tree.
