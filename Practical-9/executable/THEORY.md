# Practical 9: Dynamic Programming — 0/1 Knapsack, Matrix Chain Multiplication, and LCS

| Script | Implements |
|---|---|
| `9a_knapsack_01.py` | 0/1 Knapsack: 2D DP table, item-index reconstruction, DP table display |
| `9b_matrix_chain_multiplication.py` | Matrix Chain Multiplication: interval DP, split table, optimal parenthesization |
| `9c_longest_common_subsequence.py` | Longest Common Subsequence: 2D DP table, backtracking reconstruction |

## Aim
To solve classic optimization and sequence problems — **0/1 Knapsack**, **Matrix Chain Multiplication (MCM)**, and **Longest Common Subsequence (LCS)** — using bottom-up **Dynamic Programming (DP)** with solution reconstruction.

---

## 1. Concept: Overlapping Subproblems & Optimal Substructure

Dynamic Programming applies when a problem exhibits two properties:
1. **Optimal Substructure**: an optimal solution to the whole problem can be constructed from optimal solutions to its subproblems.
   - *0/1 Knapsack*: best value for `(i items, capacity w)` builds on `(i-1, w)` and `(i-1, w - wt[i-1])`.
   - *MCM*: optimal parenthesization of $A_i \dots A_j$ splits at some $k$ where both $A_i \dots A_k$ and $A_{k+1} \dots A_j$ are parenthesized optimally.
   - *LCS*: an LCS of `X[0..i-1]` and `Y[0..j-1]` extends an LCS of their prefixes.
2. **Overlapping Subproblems**: naive recursion recomputes the exact same subproblem states exponentially many times; DP stores each subproblem's result once in a table so each distinct state is solved at most once.

---

## 2. Algorithms

### 0/1 Knapsack: KNAPSACK-01(weights, profits, W)
- **State**: `dp[i][w]` = maximum profit using the first `i` items within capacity `w` ($0 \le i \le n, 0 \le w \le W$).
- **Base case**: `dp[0][w] = 0` for all `w`.
- **Transition**:
  $$\text{dp}[i][w] = \begin{cases} \max\bigl(\text{dp}[i-1][w],\; \text{profits}[i-1] + \text{dp}[i-1][w - \text{weights}[i-1]]\bigr) & \text{if } \text{weights}[i-1] \le w \\ \text{dp}[i-1][w] & \text{otherwise} \end{cases}$$
- **Reconstruction**: walk $i = n \dots 1$ starting at $w = W$; if `dp[i][w] != dp[i-1][w]`, item `i - 1` was chosen and `w -= weights[i - 1]`.

### Matrix Chain Multiplication: MATRIX-CHAIN-ORDER(p)
- Given dimensions $p[0..n]$ ($A_i$ is $p[i] \times p[i+1]$ for $0 \le i < n$):
- **State**: `dp[i][j]` = minimum scalar multiplications to compute $A_{i+1} \cdots A_{j+1}$, and `split[i][j]` = split index $k$.
- **Base case**: `dp[i][i] = 0`.
- **Transition** (increasing chain length $L = 2 \dots n$):
  $$\text{dp}[i][j] = \min_{i \le k < j} \bigl(\text{dp}[i][k] + \text{dp}[k+1][j] + p[i] \cdot p[k+1] \cdot p[j+1]\bigr)$$
- **Reconstruction**: recursively format `"A{i+1}"` for $i = j$, else `"(" + build(i, k) + build(k+1, j) + ")"`.

### Longest Common Subsequence: LCS(X, Y)
- **State**: `dp[i][j]` = length of LCS of `X[:i]` and `Y[:j]` ($0 \le i \le m, 0 \le j \le n$).
- **Base case**: `dp[0][j] = dp[i][0] = 0`.
- **Transition**:
  $$\text{dp}[i][j] = \begin{cases} 1 + \text{dp}[i-1][j-1] & \text{if } X[i-1] == Y[j-1] \\ \max(\text{dp}[i-1][j],\; \text{dp}[i][j-1]) & \text{otherwise} \end{cases}$$
- **Reconstruction**: start at `(m, n)`; if `X[i-1] == Y[j-1]`, prepend character and move diagonally `(i-1, j-1)`; else move to whichever of `(i-1, j)` or `(i, j-1)` is larger, then reverse.

---

## 3. Complexity

| Problem | DP Time Complexity | DP Space (with reconstruction) | Space (value only) | Naive Recursive Time |
|---|---|---|---|---|
| **0/1 Knapsack** | $O(n \cdot W)$ (pseudo-polynomial) | $O(n \cdot W)$ | $O(W)$ (1D rolling array) | $O(2^n)$ |
| **Matrix Chain Multiplication** | $O(n^3)$ | $O(n^2)$ | $O(n^2)$ | $\Omega(4^n / n^{3/2})$ (Catalan) |
| **Longest Common Subsequence** | $O(m \cdot n)$ | $O(m \cdot n)$ | $O(\min(m, n))$ | $O(2^{m+n})$ |

---

## 4. Memoization (Top-Down) vs Tabulation (Bottom-Up)

| Aspect | Memoization (Top-Down) | Tabulation (Bottom-Up) |
|---|---|---|
| Execution style | Recursive calls + cache (`@lru_cache` / dict) | Iterative nested loops filling a DP table |
| Subproblems solved | Only states reachable from the root query | All states up to the target dimensions |
| Stack overhead | $O(\text{recursion depth})$ (risks stack overflow) | **$O(1)$ call-stack overhead** |
| Space optimization | Harder to compress dimensions | Easy rolling-row optimization ($O(W)$ or $O(n)$) |
| Best fit | Sparse state spaces, irregular transitions | Dense tables (Knapsack, MCM, LCS) & fast loops |

---

## 5. Dry Run

- **0/1 Knapsack**: `weights = [1, 3, 4, 5]`, `profits = [1, 4, 5, 7]`, `capacity = 7`:
  - `dp[4][7] = 9`. Backtracking from `(4, 7)`: `dp[4][7] == dp[3][7] == 9` (skip item 3: w=5,p=7), `dp[3][7] = 9 != dp[2][7] = 5` (pick item 2: w=4,p=5 → `w = 3`), `dp[2][3] = 4 != dp[1][3] = 1` (pick item 1: w=3,p=4 → `w = 0`).
  - Optimal profit = **`9`**, selected items = **`[1, 2]`** (weights `3 + 4 = 7`, profits `4 + 5 = 9`).
- **MCM**: `p = [10, 20, 30, 40, 30]` (4 matrices $A_1: 10{\times}20, A_2: 20{\times}30, A_3: 30{\times}40, A_4: 40{\times}30$):
  - Length 2: `dp[0][1]=6000`, `dp[1][2]=24000`, `dp[2][3]=36000`.
  - Length 3: `dp[0][2]=18000` (split at $k=1$: `(A1A2)A3`), `dp[1][3]=48000`.
  - Length 4: `dp[0][3] = dp[0][2] + dp[3][3] + 10*40*30 = 18000 + 0 + 12000 = 30000` ($k=2$).
  - Minimum multiplications = **`30000`**, parenthesization = **`(((A1A2)A3)A4)`**.
- **LCS**: `X = "AGGTAB"`, `Y = "GXTXAYB"`:
  - `dp[6][7] = 4`. Backtracking matches `'B'`, `'A'`, `'T'`, `'G'` → **`"GTAB"`** (length **`4`**).

---

## 6. Viva Questions

1. **Why is 0/1 Knapsack called *pseudo-polynomial* rather than strictly polynomial?**
   Its runtime $O(nW)$ is polynomial in the numerical value of $W$, which is exponential ($O(n \cdot 2^{\log_2 W})$) in the number of bits needed to represent $W$.
2. **Why can Fractional Knapsack be solved greedily by profit/weight ratio, while 0/1 Knapsack cannot?**
   In 0/1 Knapsack items cannot be split, so picking the highest ratio item can leave unusable capacity that yields less total profit than a combination of larger items (greedy choice property fails).
3. **Why does Matrix Chain Multiplication iterate by increasing chain length `length = 2..n` instead of row-by-row?**
   Computing `dp[i][j]` depends on shorter intervals `dp[i][k]` and `dp[k+1][j]`. Iterating by `length` guarantees every shorter subchain is already finalized before larger chains are evaluated.
4. **How many ways are there to parenthesize $n$ matrices?**
   The $(n - 1)$-th Catalan number $C_{n-1} = \frac{1}{n}\binom{2n-2}{n-1} = \Omega(4^n / n^{3/2})$, which is why brute-force search explodes and DP reduces it to $O(n^3)$.
5. **What is the difference between a *substring* and a *subsequence* in LCS?**
   A **substring** must be contiguous in the original string, whereas a **subsequence** preserves relative left-to-right order without requiring characters to be adjacent.
6. **Can two different strings have multiple valid Longest Common Subsequences of the same maximum length?**
   Yes (e.g., `"ABC"` and `"ACB"` have two LCS strings `"AB"` and `"AC"`, both of length 2). Which one backtracking returns depends on tie-breaking (`>=` vs `>` when `dp[i-1][j] == dp[i][j-1]`).
