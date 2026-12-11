"""Practical 10(a): N-Queens Problem (Backtracking).

Aim:
    Solve the N-Queens problem using backtracking with O(1) column and
    diagonal conflict checks, supporting first-solution retrieval, total
    solution counting, all-solution enumeration, and N = 2, 3 unsolvable
    handling.

Complexity (N = board dimension):
    time  : O(N!) worst-case search with diagonal pruning
    space : O(N) recursion stack and conflict sets (+ O(S * N^2) to store S boards)

Usage:
    python 10a_n_queens.py           # self-check, then interactive menu
    python 10a_n_queens.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import List, Optional, Set


def solve_n_queens(n: int) -> Optional[List[List[int]]]:
    """Returns one N x N board (1 = Queen, 0 = empty), or None if unsolvable."""
    if n < 1:
        raise ValueError("Board size N must be >= 1")
    # N = 2 and N = 3 have no non-attacking queen placement
    if n in (2, 3):
        return None

    # Track occupied columns and diagonals in O(1); main diag = r-c, anti-diag = r+c
    placement: List[int] = [-1] * n
    cols: Set[int] = set()
    diag1: Set[int] = set()  # row - col
    diag2: Set[int] = set()  # row + col

    def backtrack(row: int) -> bool:
        # Base case: all N rows hold non-attacking queens
        if row == n:
            return True
        for col in range(n):
            # Prune columns or diagonals already attacked by an earlier row's queen
            if col in cols or (row - col) in diag1 or (row + col) in diag2:
                continue
            # Place queen and mark column + both diagonals
            placement[row] = col
            cols.add(col)
            diag1.add(row - col)
            diag2.add(row + col)
            if backtrack(row + 1):
                return True
            # Undo placement (backtrack) before trying the next column
            cols.remove(col)
            diag1.remove(row - col)
            diag2.remove(row + col)
        return False

    if not backtrack(0):
        return None
    return [[1 if c == placement[r] else 0 for c in range(n)] for r in range(n)]


def solve_all_n_queens(n: int) -> List[List[int]]:
    """Returns all valid solutions as row->column index lists."""
    if n < 1:
        raise ValueError("Board size N must be >= 1")
    if n in (2, 3):
        return []

    solutions: List[List[int]] = []
    placement: List[int] = [-1] * n
    cols: Set[int] = set()
    diag1: Set[int] = set()
    diag2: Set[int] = set()

    # Enumerate every valid placement by continuing search after recording each solution
    def backtrack(row: int) -> None:
        if row == n:
            solutions.append(list(placement))
            return
        for col in range(n):
            if col in cols or (row - col) in diag1 or (row + col) in diag2:
                continue
            placement[row] = col
            cols.add(col)
            diag1.add(row - col)
            diag2.add(row + col)
            backtrack(row + 1)
            # Restore conflict sets on backtrack
            cols.remove(col)
            diag1.remove(row - col)
            diag2.remove(row + col)

    backtrack(0)
    return solutions


def count_n_queens(n: int) -> int:
    """Returns the total number of distinct N-Queens solutions."""
    return len(solve_all_n_queens(n))


def format_board(board: List[List[int]]) -> List[str]:
    """Formats a 0/1 N-Queens board using 'Q' and '.' symbols."""
    return [" ".join("Q" if cell else "." for cell in row) for row in board]


def _is_valid_board(board: List[List[int]]) -> bool:
    n = len(board)
    if n == 0 or any(len(row) != n for row in board):
        return False
    queens: List[tuple] = []
    for r in range(n):
        for c in range(n):
            if board[r][c] == 1:
                queens.append((r, c))
            elif board[r][c] != 0:
                return False
    if len(queens) != n:
        return False
    # Verify N distinct rows, columns, and both diagonal orientations
    rows = {r for r, _ in queens}
    cols = {c for _, c in queens}
    d1 = {r - c for r, c in queens}
    d2 = {r + c for r, c in queens}
    return len(rows) == len(cols) == len(d1) == len(d2) == n


def demo() -> None:
    """Deterministic walkthrough of N-Queens solutions and counts."""
    print("=" * 55)
    print("  PRACTICAL 10(a): N-QUEENS BACKTRACKING")
    print("=" * 55)

    for n in (4, 8):
        board = solve_n_queens(n)
        total = count_n_queens(n)
        print(f"N = {n} -> total solutions = {total}, first solution:")
        assert board is not None
        for line in format_board(board):
            print("  " + line)
        print()

    for n in (2, 3):
        print(f"N = {n} -> solution = {solve_n_queens(n)} (count={count_n_queens(n)})")


def self_check() -> None:
    """Assert-based tests for valid placements, unsolvable N=2,3, and known counts."""
    # Invalid N
    for bad in (0, -2):
        try:
            solve_n_queens(bad)
            raise AssertionError(f"Expected ValueError for N={bad}")
        except ValueError:
            pass

    # N = 1 (trivial) and N = 2, 3 (unsolvable)
    b1 = solve_n_queens(1)
    assert b1 == [[1]] and _is_valid_board(b1) and count_n_queens(1) == 1
    assert solve_n_queens(2) is None and count_n_queens(2) == 0
    assert solve_n_queens(3) is None and count_n_queens(3) == 0

    # Known exact counts for N = 4..8
    expected_counts = {4: 2, 5: 10, 6: 4, 7: 40, 8: 92}
    for n, expected in expected_counts.items():
        first = solve_n_queens(n)
        assert first is not None and _is_valid_board(first)
        all_sols = solve_all_n_queens(n)
        assert len(all_sols) == expected
        # Every enumerated solution must be unique and valid
        assert len({tuple(s) for s in all_sols}) == expected
        for sol in all_sols:
            board = [[1 if c == sol[r] else 0 for c in range(n)] for r in range(n)]
            assert _is_valid_board(board)

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def _ask_n(prompt: str, default: int = 4) -> Optional[int]:
    raw = _ask(prompt)
    if raw == "":
        return default
    try:
        n = int(raw)
        if n >= 1:
            return n
    except ValueError:
        pass
    print("  Invalid N. Enter a positive integer >= 1 (e.g. 4 or 8).")
    return None


def menu() -> None:
    """Interactive N-Queens menu; invalid input never raises."""
    options = [
        "Solve N-Queens (First Solution & Count)",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ N-QUEENS MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                n = _ask_n("Enter board size N (default 4): ", default=4)
                if n is None:
                    continue
                if n > 12:
                    board = solve_n_queens(n)
                    print(f"  N = {n} (skipping full enumeration for N > 12)")
                else:
                    board = solve_n_queens(n)
                    total = count_n_queens(n)
                    print(f"  N = {n}, Total Solutions = {total}")
                if board is None:
                    print("  No Solution Exists.")
                else:
                    print("  First Solution:")
                    for line in format_board(board):
                        print("    " + line)
            elif choice == "2":
                demo()
            elif choice == "3":
                print("Exiting.")
                return
            else:
                print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Practical 10(a): N-Queens Problem")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="run demo() and self_check() without any input",
    )
    args = parser.parse_args()
    if args.demo:
        demo()
        self_check()
    else:
        self_check()
        menu()


if __name__ == "__main__":
    main()
