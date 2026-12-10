# Practical 3: AVL Tree and Red-Black Tree

| Script | Implements |
|---|---|
| `3a_avl_tree.py` | AVL Tree: insert, delete, search, LL/RR/LR/RL rotations, balance factors, traversals |
| `3b_red_black_tree.py` | Red-Black Tree: insert, delete, search, color/black-height invariants, fixups, traversals |

## Aim
To implement self-balancing Binary Search Trees — an **AVL Tree** (height-balanced) and a **Red-Black Tree** (color-balanced) — supporting insertion, deletion, searching, and traversals while guaranteeing $O(\log n)$ worst-case height.

---

## 1. Concept

### Why Self-Balancing BSTs?
A plain Binary Search Tree (BST) degenerates into a skewed chain of height $n$ when keys arrive in sorted or nearly sorted order, degrading search, insert, and delete from $O(\log n)$ to $O(n)$. Self-balancing trees restore structural balance after every mutation using local pointer rotations (and recoloring in Red-Black trees).

### AVL Tree (Adelson-Velsky & Landis)
An AVL tree is a BST in which every node $v$ maintains a **balance factor**:
$$\text{bf}(v) = \text{height}(v.\text{left}) - \text{height}(v.\text{right}) \in \{-1, 0, +1\}$$
- $\text{bf}(v) > 0$: left-heavy; $\text{bf}(v) < 0$: right-heavy; $\text{bf}(v) = 0$: perfectly balanced.
- If an insertion or deletion causes $|\text{bf}(v)| = 2$, local single or double rotations restore the invariant.
- Strict height bound: $h < 1.44 \log_2(n + 2) - 0.328$.

### Red-Black Tree
A Red-Black tree is a BST where each node stores a color (`RED` or `BLACK`) and external null pointers are treated as a shared `BLACK` sentinel (`NIL`), satisfying **five invariants**:
1. Every node is either `RED` or `BLACK`.
2. The root is `BLACK`.
3. Every leaf (`NIL`) is `BLACK`.
4. **No Red-Red parent-child**: if a node is `RED`, both its children are `BLACK`.
5. **Equal black-height**: every simple path from any node $v$ to a descendant `NIL` leaf contains the same number of `BLACK` nodes ($\text{bh}(v)$).

Consequence: the longest root-to-leaf path (alternating `BLACK`/`RED`) is at most twice the shortest (all `BLACK`), giving $h \le 2 \log_2(n + 1)$.

---

## 2. Algorithms

### AVL Rotations (LL, RR, LR, RL)
Let $v$ be the lowest ancestor with $|\text{bf}(v)| = 2$:

| Case | Condition | Repair |
|---|---|---|
| **LL** | $\text{bf}(v) > 1$ and $\text{bf}(v.\text{left}) \ge 0$ | Single **Right Rotation** at $v$ |
| **RR** | $\text{bf}(v) < -1$ and $\text{bf}(v.\text{right}) \le 0$ | Single **Left Rotation** at $v$ |
| **LR** | $\text{bf}(v) > 1$ and $\text{bf}(v.\text{left}) < 0$ | **Left Rotation** at $v.\text{left}$, then **Right Rotation** at $v$ |
| **RL** | $\text{bf}(v) < -1$ and $\text{bf}(v.\text{right}) > 0$ | **Right Rotation** at $v.\text{right}$, then **Left Rotation** at $v$ |

```text
LL (Right Rotate at y):        RR (Left Rotate at x):
      y             x                x             y
     / \           / \              / \           / \
    x   T3  ===>  T1  y            T1  y   ===>  x   T3
   / \               / \              / \       / \
  T1  T2            T2  T3           T2  T3    T1  T2
```

### AVL: INSERT(node, key) and DELETE(node, key)
1. Perform standard recursive BST `insert` or `delete` (3 cases for delete: leaf, 1 child, 2 children via inorder successor).
2. On the recursion unwind, update `node.height = 1 + max(h(left), h(right))`.
3. Compute `bf = h(left) - h(right)` and apply LL, RR, LR, or RL rotation if $|\text{bf}| > 1$.
   - Insertion needs at most **1** single or double rotation (stops rebalancing once height is restored).
   - Deletion may propagate rotations up to the root: $O(\log n)$ rotations in the worst case.

### Red-Black: INSERT(key) & RB-INSERT-FIXUP(z)
1. Perform standard BST insert with `NIL` sentinels; color the new node $z$ **`RED`**.
2. While `z.parent.color == RED` (with $p = z.\text{parent}$, $g = p.\text{parent}$, and $u$ = sibling of $p$):
   - **Case 1 (Uncle $u$ is `RED`)**: recolor $p \to \text{BLACK}$, $u \to \text{BLACK}$, $g \to \text{RED}$; set $z = g$ and repeat upward.
   - **Case 2 (Uncle $u$ is `BLACK`, inner child — LR or RL)**: rotate $z$ toward the outer side (`left_rotate(p)` if $p$ is left child and $z = p.\text{right}$; `right_rotate(p)` symmetrically) to convert into Case 3.
   - **Case 3 (Uncle $u$ is `BLACK`, outer child — LL or RR)**: recolor $p \to \text{BLACK}$, $g \to \text{RED}$, and rotate $g$ away from $p$ (`right_rotate(g)` or `left_rotate(g)`). Loop terminates.
3. Finally set `root.color = BLACK`.

### Red-Black: DELETE(key) & RB-DELETE-FIXUP(x)
1. Locate node $z$. If $z$ has 2 children, replace $z$ via its inorder successor $y$ (which takes $z$'s color), and let $x$ be the child that moves into the spliced-out position.
2. If the removed node's original color was `RED`, no invariant is violated. If it was `BLACK`, path black-height dropped by 1 at $x$, so run `RB-DELETE-FIXUP(x)`:
3. While $x \ne \text{root}$ and `x.color == BLACK` (with sibling $w$ of $x$, shown for $x = x.\text{parent.left}$; right-child case is symmetric):
   - **Case 1 ($w$ is `RED`)**: recolor $w \to \text{BLACK}$, $x.\text{parent} \to \text{RED}$, `left_rotate(x.parent)`, update $w = x.\text{parent.right}$ (reduces to Cases 2, 3, or 4).
   - **Case 2 ($w$ is `BLACK`, both $w.\text{left}$ and $w.\text{right}$ are `BLACK`)**: recolor $w \to \text{RED}$, move double-black up via $x = x.\text{parent}$.
   - **Case 3 ($w$ is `BLACK`, $w.\text{left}$ is `RED`, $w.\text{right}$ is `BLACK`)**: recolor $w.\text{left} \to \text{BLACK}$, $w \to \text{RED}$, `right_rotate(w)`, update $w = x.\text{parent.right}$ (converts to Case 4).
   - **Case 4 ($w$ is `BLACK`, $w.\text{right}$ is `RED`)**: set $w.\text{color} = x.\text{parent.color}$, $x.\text{parent.color} = \text{BLACK}$, $w.\text{right.color} = \text{BLACK}$, `left_rotate(x.parent)`, set $x = \text{root}$ to terminate.
4. Set `x.color = BLACK`.

---

## 3. Complexity

| Operation | AVL Tree | Red-Black Tree |
|---|---|---|
| Search | $O(\log n)$ | $O(\log n)$ |
| Insert | $O(\log n)$ ($\le 2$ single rotations) | $O(\log n)$ ($\le 2$ rotations, $O(\log n)$ recolors) |
| Delete | $O(\log n)$ ($O(\log n)$ rotations worst) | $O(\log n)$ ($\le 3$ rotations, $O(\log n)$ recolors) |
| Min / Max | $O(\log n)$ | $O(\log n)$ |
| Traversals (In/Pre/Post) | $O(n)$ | $O(n)$ |
| Worst-case height | $\approx 1.44 \log_2(n + 2)$ | $\le 2 \log_2(n + 1)$ |
| Space | $O(n)$ (+ `height` int per node) | $O(n)$ (+ `color` bit & `parent` pointer) |

---

## 4. AVL Tree vs Red-Black Tree

| Aspect | AVL Tree | Red-Black Tree |
|---|---|---|
| Balance criterion | Strict: $|\text{bf}(v)| \le 1$ | Relaxed: equal black-height, no Red-Red |
| Maximum height | $1.44 \log_2 n$ (shorter) | $2 \log_2 n$ (taller) |
| Search performance | Slightly faster (smaller height) | Slightly slower in worst case |
| Insert / Delete rotations | Up to $O(\log n)$ rotations on delete | Always $O(1)$ rotations ($\le 2$ insert, $\le 3$ delete) |
| Extra metadata per node | Integer `height` (or 2-bit `bf`) | 1-bit `color` (+ `parent` pointer) |
| Real-world usage | Read-heavy indexes, database lookups | Write-heavy maps (`std::map`, `TreeMap`, Linux CFS / epoll) |

---

## 5. Dry Run

Input sequence: **`[10, 20, 30, 40, 50, 25]`**

### AVL Tree Trace
| Step | Insert | Imbalance / Repair | Root | Height | Rotations |
|---|---|---|---|---|---|
| 1 | `10` | None | 10 | 1 | 0 |
| 2 | `20` | None (`bf(10) = -1`) | 10 | 2 | 0 |
| 3 | `30` | `bf(10) = -2`, RR → Left rotate at `10` | 20 | 2 | 1 |
| 4 | `40` | None (`bf(20) = -1`) | 20 | 3 | 1 |
| 5 | `50` | `bf(30) = -2`, RR → Left rotate at `30` | 20 | 3 | 2 |
| 6 | `25` | `bf(20) = -2`, `bf(40) = +1`, RL → Right at `40`, Left at `20` | **30** | **3** | **4** |

Final AVL Tree:
```text
        30 (bf=0)
       /         \
    20 (bf=0)    40 (bf=-1)
    /      \            \
10 (0)    25 (0)       50 (0)
```
- Inorder: `[10, 20, 25, 30, 40, 50]` | Preorder: `[30, 20, 10, 25, 40, 50]`

### Red-Black Tree Trace
| Step | Insert | Violation / Fixup | Root | Black-Height | Rotations |
|---|---|---|---|---|---|
| 1 | `10` | Root colored `BLACK` | `10(B)` | 1 | 0 |
| 2 | `20` | `20(R)` under `10(B)` — valid | `10(B)` | 1 | 0 |
| 3 | `30` | Parent `20(R)`, Uncle `NIL(B)` → Case 3 RR: recolor + Left rotate at `10` | `20(B)` | 2 | 1 |
| 4 | `40` | Parent `30(R)`, Uncle `10(R)` → Case 1: recolor `10(B), 30(B), 20(R→B)` | `20(B)` | 2 | 1 |
| 5 | `50` | Parent `40(R)`, Uncle `NIL(B)` → Case 3 RR: recolor + Left rotate at `30` | `20(B)` | 2 | 2 |
| 6 | `25` | Parent `30(R)`, Uncle `50(R)` → Case 1: recolor `30(B), 50(B), 40(R)` | **`20(B)`** | **2** | **2** |

Final Red-Black Tree:
```text
        20(B)
       /     \
    10(B)    40(R)
            /     \
         30(B)    50(B)
         /
      25(R)
```
- Inorder (colored): `10(B) 20(B) 25(R) 30(B) 40(R) 50(B)` | Preorder: `[20, 10, 40, 30, 25, 50]`

---

## 6. Viva Questions

1. **What is the balance factor in an AVL tree, and what values are allowed?**
   $\text{bf}(v) = \text{height}(\text{left}) - \text{height}(\text{right})$. Every node must satisfy $\text{bf}(v) \in \{-1, 0, +1\}$.
2. **When is a double rotation (LR or RL) required instead of a single rotation?**
   When the imbalance forms a "zig-zag" path — e.g., left-heavy parent ($\text{bf} = +2$) with a right-heavy left child ($\text{bf} = -1$) requires LR (left rotate child, then right rotate parent).
3. **State the five properties of a Red-Black Tree.**
   (1) Nodes are RED or BLACK; (2) Root is BLACK; (3) `NIL` leaves are BLACK; (4) No two adjacent RED nodes; (5) Every root-to-`NIL` path has the same number of BLACK nodes.
4. **Why is a newly inserted node always colored RED in a Red-Black Tree?**
   Inserting a `RED` node never violates the equal black-height property (Property 5), which is harder to fix globally. At worst it creates a local Red-Red violation (Property 4) or RED root (Property 2), both fixed along one root path.
5. **How many rotations does Red-Black insertion or deletion perform at most?**
   Insertion performs at most **2** rotations; deletion performs at most **3** rotations (Case 3 + Case 4, or Case 1 + Case 3 + Case 4), while recoloring may take $O(\log n)$ steps.
6. **When would you choose an AVL Tree over a Red-Black Tree (and vice versa)?**
   Choose **AVL** for lookup-intensive workloads because stricter balancing gives smaller height ($\approx 1.44 \log_2 n$). Choose **Red-Black** for write-heavy maps/sets because bounded $O(1)$ rotations make frequent inserts and deletes faster.
