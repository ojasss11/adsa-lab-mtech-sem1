"""Practical 9(b): Matrix Chain Multiplication (Dynamic Programming).

Aim:
    Determine the optimal parenthesization of a chain of n matrices with
    dimensions p[0..n] (where matrix A_i has shape p[i-1] x p[i]) so as to
    minimize scalar multiplications, reconstructing the parenthesized expression.

Complexity (n = number of matrices = len(p) - 1):
    time  : O(n^3) bottom-up interval DP
    space : O(n^2) cost and split tables

Usage:
    python 9b_matrix_chain_multiplication.py           # self-check, then interactive menu
    python 9b_matrix_chain_multiplication.py --demo    # demo + self-check, no input needed
"""

import argparse
import math
import random
from typing import List, Optional, Sequence, Tuple


def _build_parenthesization(split: List[List[int]], i: int, j: int) -> str:
    # Base case: single matrix needs no parentheses
    if i == j:
        return f"A{i + 1}"
    # Recursively parenthesize left [i..k] and right [k+1..j] subchains around optimal split k
    k = split[i][j]
    left = _build_parenthesization(split, i, k)
    right = _build_parenthesization(split, k + 1, j)
    return f"({left}{right})"


def matrix_chain_order(
    p: Sequence[int],
) -> Tuple[int, str, List[List[int]]]:
    """Returns (min_scalar_multiplications, parenthesization, dp_table)."""
    if any(d <= 0 for d in p):
        raise ValueError("All matrix dimensions must be positive integers")

    # n matrices exist for n + 1 dimension entries; <= 1 matrix needs 0 multiplications
    n = len(p) - 1
    if n <= 0:
        return 0, "", []
    if n == 1:
        return 0, "A1", [[0]]

    # dp[i][j] = min scalar multiplications for A_{i+1}..A_{j+1}; split[i][j] = argmin k
    dp: List[List[int]] = [[0] * n for _ in range(n)]
    split: List[List[int]] = [[0] * n for _ in range(n)]

    # Interval DP: iterate by subchain length so shorter subproblems are solved first
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            best_cost = math.inf
            best_k = i
            # Try every split k between i and j-1; outer product costs p[i]*p[k+1]*p[j+1]
            for k in range(i, j):
                cost = dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]
                if cost < best_cost:
                    best_cost = cost
                    best_k = k
            dp[i][j] = int(best_cost)
            split[i][j] = best_k

    return dp[0][n - 1], _build_parenthesization(split, 0, n - 1), dp


def matrix_chain_multiplication(p: Sequence[int]) -> int:
    """Returns minimum scalar multiplications for dimension chain p."""
    min_cost, _, _ = matrix_chain_order(p)
    return min_cost


def format_dp_table(dp: List[List[int]]) -> List[str]:
    """Formats the n x n upper-triangular MCM cost table."""
    if not dp:
        return []
    n = len(dp)
    width = max(len(str(v)) for row in dp for v in row)
    width = max(width, 2)
    header = "  i\\j | " + " ".join(f"{j + 1:>{width}}" for j in range(n))
    sep = "  " + "-" * (len(header) - 2)
    lines = [header, sep]
    for i in range(n):
        cells = [
            f"{dp[i][j]:>{width}}" if j >= i else f"{'.':>{width}}"
            for j in range(n)
        ]
        lines.append(f"  {i + 1:<3} | " + " ".join(cells))
    return lines


def _eval_parens_cost(expr: str, p: Sequence[int]) -> int:
    """Evaluates scalar multiplication cost directly from a parenthesized string."""
    idx = 0

    # Recursive-descent parser over expr returning (cost, rows, cols)
    def parse() -> Tuple[int, int, int]:
        nonlocal idx
        if expr[idx] == "A":
            idx += 1
            start = idx
            while idx < len(expr) and expr[idx].isdigit():
                idx += 1
            m_idx = int(expr[start:idx]) - 1
            return 0, p[m_idx], p[m_idx + 1]
        assert expr[idx] == "("
        idx += 1
        c1, r1, c_mid = parse()
        c2, r_mid, c_out = parse()
        assert expr[idx] == ")" and c_mid == r_mid
        idx += 1
        return c1 + c2 + r1 * c_mid * c_out, r1, c_out

    cost, _, _ = parse()
    assert idx == len(expr)
    return cost


def _brute_force_mcm(p: Sequence[int], i: int, j: int) -> int:
    if i == j:
        return 0
    return min(
        _brute_force_mcm(p, i, k)
        + _brute_force_mcm(p, k + 1, j)
        + p[i] * p[k + 1] * p[j + 1]
        for k in range(i, j)
    )


def demo() -> None:
    """Deterministic walkthrough of Matrix Chain Multiplication DP."""
    print("=" * 55)
    print("  PRACTICAL 9(b): MATRIX CHAIN MULTIPLICATION")
    print("=" * 55)

    dims = [10, 20, 30, 40, 30]
    min_cost, parens, dp = matrix_chain_order(dims)
    print("Dimensions            :", dims)
    print("Matrices              :", [f"A{i+1}({dims[i]}x{dims[i+1]})" for i in range(len(dims) - 1)])
    print("Minimum Multiplications:", min_cost)
    print("Optimal Parentheses   :", parens)
    print("\nDP Cost Table:")
    for line in format_dp_table(dp):
        print(line)


def self_check() -> None:
    """Assert-based tests for edge cases, parenthesization, and brute-force cross-check."""
    # Empty / single-dimension / single-matrix cases
    assert matrix_chain_order([])[:2] == (0, "")
    assert matrix_chain_order([10])[:2] == (0, "")
    assert matrix_chain_order([10, 20])[:2] == (0, "A1")

    # Non-positive dimension validation
    for bad in ([0, 10, 20], [10, -5, 20]):
        try:
            matrix_chain_order(bad)
            raise AssertionError(f"Expected ValueError for {bad}")
        except ValueError:
            pass

    # Two matrices and canonical sequences
    cost2, parens2, _ = matrix_chain_order([10, 20, 30])
    assert cost2 == 6000 and parens2 == "(A1A2)"

    dims = [10, 20, 30, 40, 30]
    cost, parens, _ = matrix_chain_order(dims)
    assert cost == 30000 and parens == "(((A1A2)A3)A4)"
    assert _eval_parens_cost(parens, dims) == cost

    clrs_dims = [30, 35, 15, 5, 10, 20, 25]
    c_cost, c_parens, _ = matrix_chain_order(clrs_dims)
    assert c_cost == 15125 and c_parens == "((A1(A2A3))((A4A5)A6))"
    assert _eval_parens_cost(c_parens, clrs_dims) == c_cost

    # Randomized cross-check against brute-force recursion
    rng = random.Random(42)
    for _ in range(80):
        n = rng.randint(2, 7)
        rp = [rng.randint(1, 25) for _ in range(n + 1)]
        dp_cost, r_parens, _ = matrix_chain_order(rp)
        bf_cost = _brute_force_mcm(rp, 0, n - 1)
        assert dp_cost == bf_cost
        assert _eval_parens_cost(r_parens, rp) == dp_cost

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


def _ask_dims(prompt: str) -> Optional[List[int]]:
    raw = _ask(prompt)
    if not raw:
        print("  No dimensions entered.")
        return None
    try:
        return [int(t) for t in raw.replace(",", " ").split()]
    except ValueError:
        print("  Invalid input. Enter space-separated positive integers, e.g. 10 20 30 40 30")
        return None


def menu() -> None:
    """Interactive Matrix Chain Multiplication menu; invalid input never raises."""
    options = [
        "Compute Optimal Parenthesization (Custom Dimensions)",
        "Solve Sample Case",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ MATRIX CHAIN MULTIPLICATION MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                dims = _ask_dims("Enter dimension chain p0 p1 ... pn: ")
                if dims is None:
                    continue
                try:
                    min_cost, parens, dp = matrix_chain_order(dims)
                except ValueError as exc:
                    print(f"  Error: {exc}")
                    continue
                if not parens:
                    print("  Need at least 2 dimensions (1 matrix). Cost = 0.")
                    continue
                print(f"  Minimum Multiplications : {min_cost}")
                print(f"  Optimal Parentheses     : {parens}")
                if len(dp) <= 10:
                    print("  DP Cost Table:")
                    for line in format_dp_table(dp):
                        print(line)
            elif choice == "2":
                dims = [10, 20, 30, 40, 30]
                min_cost, parens, dp = matrix_chain_order(dims)
                print(f"  Dimensions              : {dims}")
                print(f"  Minimum Multiplications : {min_cost}")
                print(f"  Optimal Parentheses     : {parens}")
                for line in format_dp_table(dp):
                    print(line)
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
    parser = argparse.ArgumentParser(
        description="Practical 9(b): Matrix Chain Multiplication DP"
    )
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
