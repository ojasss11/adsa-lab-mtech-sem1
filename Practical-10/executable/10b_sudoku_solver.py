"""Practical 10(b): 9x9 Sudoku Solver (Backtracking).

Aim:
    Solve a standard 9x9 Sudoku puzzle using recursive backtracking while
    validating grid bounds (9x9, integers 0..9) and checking initial
    row/column/3x3-box consistency before searching.

Complexity:
    time  : O(9^m) worst-case where m is the number of empty cells (<= 81)
    space : O(m) recursion stack (<= 81)

Usage:
    python 10b_sudoku_solver.py           # self-check, then interactive menu
    python 10b_sudoku_solver.py --demo    # demo + self-check, no input needed
"""

import argparse
from typing import List, Optional, Tuple


Board = List[List[int]]


def validate_board(board: Board) -> None:
    """Validates that board is 9x9 with integer entries in 0..9."""
    if len(board) != 9 or any(len(row) != 9 for row in board):
        raise ValueError("Sudoku board must be strictly 9x9")
    for r in range(9):
        for c in range(9):
            val = board[r][c]
            # Exclude bool explicitly because bool is a subclass of int in Python
            if not isinstance(val, int) or isinstance(val, bool) or not (0 <= val <= 9):
                raise ValueError(f"Invalid cell value {val!r} at ({r}, {c}); expected 0..9")


def is_board_consistent(board: Board) -> bool:
    """Returns True if no non-zero digit repeats in any row, column, or 3x3 box."""
    validate_board(board)
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            val = board[r][c]
            if val == 0:
                continue
            # Map (r, c) to 3x3 box index 0..8
            b = (r // 3) * 3 + (c // 3)
            if val in rows[r] or val in cols[c] or val in boxes[b]:
                return False
            rows[r].add(val)
            cols[c].add(val)
            boxes[b].add(val)
    return True


def is_valid_solution(board: Board) -> bool:
    """Returns True if board is completely filled (1..9) and satisfies Sudoku rules."""
    try:
        validate_board(board)
    except ValueError:
        return False
    expected = set(range(1, 10))
    for i in range(9):
        if set(board[i]) != expected:
            return False
        if {board[r][i] for r in range(9)} != expected:
            return False
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box = {board[br + dr][bc + dc] for dr in range(3) for dc in range(3)}
            if box != expected:
                return False
    return True


def solve_sudoku(board: Board) -> bool:
    """Solves board in-place; returns False if inconsistent or unsolvable."""
    # Reject boards with conflicting initial clues before starting backtracking
    if not is_board_consistent(board):
        return False

    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    empties: List[Tuple[int, int]] = []

    # Pre-populate constraint sets with fixed clues and collect empty cell coordinates
    for r in range(9):
        for c in range(9):
            val = board[r][c]
            if val == 0:
                empties.append((r, c))
            else:
                rows[r].add(val)
                cols[c].add(val)
                boxes[(r // 3) * 3 + (c // 3)].add(val)

    def backtrack(idx: int) -> bool:
        # Base case: all empty cells assigned validly
        if idx == len(empties):
            return True
        r, c = empties[idx]
        b = (r // 3) * 3 + (c // 3)
        for num in range(1, 10):
            # O(1) constraint check across row, column, and 3x3 box
            if num not in rows[r] and num not in cols[c] and num not in boxes[b]:
                # Place candidate digit and update constraint sets
                board[r][c] = num
                rows[r].add(num)
                cols[c].add(num)
                boxes[b].add(num)
                if backtrack(idx + 1):
                    return True
                # Undo digit and constraint sets on dead end (backtrack)
                board[r][c] = 0
                rows[r].remove(num)
                cols[c].remove(num)
                boxes[b].remove(num)
        return False

    return backtrack(0)


def solve(board: Board) -> Optional[Board]:
    """Non-mutating wrapper returning a solved copy of board, or None."""
    copy_board = [list(row) for row in board]
    if solve_sudoku(copy_board):
        return copy_board
    return None


def sample_board() -> Board:
    return [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]


def format_board(board: Board) -> List[str]:
    """Formats a 9x9 board with 3x3 subgrid borders."""
    lines: List[str] = []
    for r in range(9):
        if r in (3, 6):
            lines.append("------+-------+------")
        parts = []
        for c in range(9):
            if c in (3, 6):
                parts.append("|")
            val = board[r][c]
            parts.append(str(val) if val != 0 else ".")
        lines.append(" ".join(parts))
    return lines


def demo() -> None:
    """Deterministic walkthrough of 9x9 Sudoku solving."""
    print("=" * 55)
    print("  PRACTICAL 10(b): 9x9 SUDOKU SOLVER")
    print("=" * 55)

    puzzle = sample_board()
    print("Initial Puzzle:")
    for line in format_board(puzzle):
        print("  " + line)

    solved = solve(puzzle)
    assert solved is not None
    print("\nSolved Sudoku:")
    for line in format_board(solved):
        print("  " + line)


def self_check() -> None:
    """Assert-based tests for solving, conflicts, bounds, and unsolvable boards."""
    # Canonical sample puzzle
    puzzle = sample_board()
    solved = solve(puzzle)
    assert solved is not None and is_valid_solution(solved)
    # Fixed clues must be preserved
    for r in range(9):
        for c in range(9):
            if puzzle[r][c] != 0:
                assert solved[r][c] == puzzle[r][c]

    # Empty 9x9 board solves cleanly
    empty_solved = solve([[0] * 9 for _ in range(9)])
    assert empty_solved is not None and is_valid_solution(empty_solved)

    # Already-solved board remains valid
    assert solve_sudoku(solved) is True and is_valid_solution(solved)

    # Bounds validation
    for bad in (
        [[0] * 9 for _ in range(8)],
        [[0] * 10 for _ in range(9)],
        [[10] + [0] * 8 for _ in range(9)],
        [[-1] + [0] * 8 for _ in range(9)],
    ):
        try:
            solve_sudoku(bad)
            raise AssertionError("Bad board shape/values must raise ValueError")
        except ValueError:
            pass

    # Initial row, column, and 3x3 box conflicts are rejected
    row_conflict = sample_board()
    row_conflict[0][2] = 5  # 5 already in row 0
    assert solve(row_conflict) is None

    col_conflict = sample_board()
    col_conflict[2][0] = 5  # 5 already in col 0
    assert solve(col_conflict) is None

    box_conflict = sample_board()
    box_conflict[2][2] = 5  # 5 already in top-left 3x3 box
    assert solve(box_conflict) is None

    # Consistent but unsolvable puzzle (row 0 missing 9, only empty cell (0,8) has 9 in col 8)
    unsolvable = [
        [1, 2, 3, 4, 5, 6, 7, 8, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 9],
    ] + [[0] * 9 for _ in range(7)]
    snapshot = [list(r) for r in unsolvable]
    assert solve_sudoku(unsolvable) is False
    assert unsolvable == snapshot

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


def _ask_custom_board() -> Optional[Board]:
    print("  Enter 9 rows of 9 integers (0 for empty, space-separated):")
    board: Board = []
    for r in range(9):
        raw = _ask(f"  Row {r + 1}: ")
        tokens = raw.replace(",", " ").split()
        if len(tokens) != 9:
            print(f"  Row {r + 1} must contain exactly 9 integers.")
            return None
        try:
            row = [int(t) for t in tokens]
        except ValueError:
            print("  Invalid input. All cells must be integers 0..9.")
            return None
        board.append(row)
    try:
        validate_board(board)
    except ValueError as exc:
        print(f"  Invalid board: {exc}")
        return None
    return board


def menu() -> None:
    """Interactive Sudoku Solver menu; invalid input never raises."""
    options = [
        "Solve Custom 9x9 Sudoku",
        "Solve Sample Puzzle",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ SUDOKU SOLVER MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                board = _ask_custom_board()
                if board is None:
                    continue
                solved = solve(board)
                if solved is None:
                    print("  No Solution Exists (conflicting or unsolvable puzzle).")
                else:
                    print("  Solved Sudoku:")
                    for line in format_board(solved):
                        print("    " + line)
            elif choice == "2":
                puzzle = sample_board()
                print("  Sample Puzzle:")
                for line in format_board(puzzle):
                    print("    " + line)
                solved = solve(puzzle)
                assert solved is not None
                print("  Solved Sudoku:")
                for line in format_board(solved):
                    print("    " + line)
            elif choice == "3":
                demo()
            elif choice == "4":
                print("Exiting.")
                return
            else:
                print(f"  Invalid choice {choice!r}. Enter a number from 1 to {len(options)}.")
    except _EndOfInput:
        print("\nInput closed. Exiting.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Practical 10(b): 9x9 Sudoku Solver")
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
