# Practical 10: Backtracking — N-Queens, Sudoku Solver, and Hamiltonian Cycle

| Script | Implements |
|---|---|
| `10a_n_queens.py` | N-Queens solver & solution counter (`O(1)` col/diagonal checks, $N=2,3$ handling) |
| `10b_sudoku_solver.py` | 9x9 Sudoku solver with bounds validation & initial conflict detection |
| `10c_hamiltonian_cycle.py` | Hamiltonian Cycle search + cycle validity & edge-closure verification |

## Aim
To solve classic constraint-satisfaction and NP-complete combinatorial search problems — **N-Queens**, **9x9 Sudoku**, and **Hamiltonian Cycle** — using **Backtracking** with pruning over an implicit state-space tree.

---

## 1. Concept: Backtracking & State-Space Tree

**Backtracking** explores candidates incrementally in a depth-first search over a **state-space tree**:
- Each node represents a partial assignment (e.g., queens placed in rows $0 \dots r-1$, digits filled so far, or vertices in a partial path).
- **Bounding / Pruning function**: before recursing into a branch, constraints are checked immediately (`is_safe` / `is_valid`). If a partial assignment already violates a rule, the entire subtree beneath it is pruned.
- **Undo step**: if no extension leads to a valid complete solution, the algorithm undoes the last choice and tries the next candidate.

---

## 2. Algorithms

### N-Queens: SOLVE-N-QUEENS(N)
1. Reject $N < 1$ (`ValueError`) and return immediately for unsolvable $N \in \{2, 3\}$.
2. Maintain `cols`, `diag1` (`row - col`), and `diag2` (`row + col`) sets for $O(1)$ safety checks (one queen per row is enforced by advancing `row` one step per recursion level).
3. At `row == N`: record solution (or return `True`).
4. For `col` in `0..N-1`: if `col`, `row - col`, and `row + col` are unused, place queen, recurse on `row + 1`, then remove from sets on backtrack.

### Sudoku Solver: SOLVE-SUDOKU(board)
1. **Validate** `board` is $9 \times 9$ with integers `0..9` (`validate_board`).
2. **Pre-check consistency**: scan non-zero clues to ensure no digit repeats in any row, column, or $3 \times 3$ box (`(row // 3) * 3 + (col // 3)`); return `False` immediately on conflict.
3. Collect empty `(r, c)` positions and pre-populate `rows[r]`, `cols[c]`, `boxes[b]` sets.
4. Recursively assign `num = 1..9` to the next empty cell when `num` is absent from its row, column, and box; undo on failure until all empty cells are filled.

### Hamiltonian Cycle: HAMILTONIAN-CYCLE(graph, start=0)
1. Validate `graph` is square $n \times n$; return `None` if $n < 3$ (no simple cycle exists).
2. Fix `path[0] = start`, `used = {start}`.
3. At `pos == n`: return `True` iff closing edge `graph[path[n - 1]][start] != 0` exists.
4. For `vertex` in `0..n-1`: if `vertex not in used` and `graph[path[pos - 1]][vertex] != 0`, append `vertex`, add to `used`, recurse on `pos + 1`, and undo on failure.

---

## 3. Complexity

| Problem | Worst-Case Time Complexity | Auxiliary Space | Problem Class |
|---|---|---|---|
| **N-Queens** | $O(N!)$ (pruned from $N^N$) | $O(N)$ (`cols`, `diag1`, `diag2`, stack) | Constraint Satisfaction |
| **9x9 Sudoku** | $O(9^m)$ ($m$ = empty cells $\le 81$) | $O(m)$ ($O(1)$ fixed $9 \times 9$) | **NP-Complete** (general $N^2{\times}N^2$) |
| **Hamiltonian Cycle** | $O(n!)$ (pruned permutations) | $O(n)$ (`path`, `used`, stack) | **NP-Complete** |

---

## 4. Backtracking vs Dynamic Programming

| Aspect | Backtracking | Dynamic Programming (DP) |
|---|---|---|
| Goal | Find **one or all valid/feasible configurations** | Find **optimal value** (min/max/count) over overlapping states |
| State reuse | Rarely reuses states (explores distinct partial paths) | Memoizes/tabulates **overlapping subproblems** |
| Tree exploration | Depth-first search with constraint pruning & undo | Bottom-up table fill or top-down memoization |
| Typical complexity | Exponential / factorial in worst case | Polynomial or pseudo-polynomial in state-table size |
| Examples | N-Queens, Sudoku, Hamiltonian Cycle, Graph Coloring | 0/1 Knapsack, MCM, LCS, Shortest Paths |

---

## 5. Dry Run

- **4-Queens ($N = 4$)**:
  1. Try `(0, 0)` → row 1 allows `(1, 2)` or `(1, 3)`, both fail in row 2/3 → backtrack.
  2. Try `(0, 1)` → `(1, 3)` → `(2, 0)` → `(3, 2)` succeeds!
  - Solution 1: `[1, 3, 0, 2]` (mirror gives `[2, 0, 3, 1]`, total **2** solutions; for $N = 8$, **92** solutions).
- **Sudoku**: Pre-check confirms all initial clues in `sample_board()` are conflict-free; backtracking fills the 51 empty cells deterministically, starting with `(0, 2) = 4, (0, 3) = 6, ...` to yield a valid $9 \times 9$ grid.
- **Hamiltonian Cycle** on 5-vertex sample graph (`0:[1,3], 1:[0,2,3,4], 2:[1,4], 3:[0,1,4], 4:[1,2,3]`):
  - `0 → 1 → 2 → 4 → 3`: all 5 vertices visited once, and edge `(3, 0)` closes the cycle **`[0, 1, 2, 4, 3, 0]`**.
  - Removing edge `(2, 4)` leaves vertex `2` with degree `1`, so no cycle can pass through `2` and return → **`None`**.

---

## 6. Viva Questions

1. **Why is no solution possible for N-Queens when $N = 2$ or $N = 3$?**
   Every queen attacks its entire row, column, and both diagonals. On a $2\times 2$ or $3\times 3$ board, placing 2 queens already leaves no safe cell in the remaining rows for a 3rd queen.
2. **How can you check diagonal conflicts in N-Queens in $O(1)$ time instead of scanning previous rows?**
   All cells on the same main diagonal share the same `row - col` difference, and all cells on the same anti-diagonal share the same `row + col` sum. Tracking them in hash sets reduces conflict checks from $O(N)$ to $O(1)$.
3. **Why must a Sudoku solver validate the initial board before starting backtracking?**
   If the input puzzle already contains duplicate digits in a row, column, or $3 \times 3$ box, backtracking would waste time searching or falsely fail only after mutating cells if not guarded first.
4. **Why does Hamiltonian Cycle check `graph[path[n-1]][start] != 0` at `pos == n`?**
   Visiting all $n$ vertices once forms a *Hamiltonian Path*; verifying the edge from the last vertex back to `start` is what closes it into a *Hamiltonian Cycle*.
5. **What is the difference between an Eulerian Cycle and a Hamiltonian Cycle?**
   An **Eulerian Cycle** visits every **edge** exactly once (solvable in $O(V + E)$ time via vertex degrees), whereas a **Hamiltonian Cycle** visits every **vertex** exactly once (NP-complete).
6. **Why do we fix vertex `0` as the starting point in `hamiltonian_cycle`?**
   Every cycle passes through all vertices, so any valid Hamiltonian cycle can be rotated to start at vertex `0`. Fixing `path[0] = 0` avoids checking $n$ redundant cyclic rotations of the same cycle.
