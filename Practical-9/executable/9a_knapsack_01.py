"""Practical 9(a): 0/1 Knapsack (Dynamic Programming).

Aim:
    Solve the 0/1 Knapsack problem using bottom-up 2D Dynamic Programming to
    compute the maximum achievable profit within weight capacity W, reconstruct
    the selected item indices, and optionally display the DP table.

Complexity (n = number of items, W = knapsack capacity):
    time  : O(n * W) pseudo-polynomial
    space : O(n * W) DP table for item reconstruction

Usage:
    python 9a_knapsack_01.py           # self-check, then interactive menu
    python 9a_knapsack_01.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import List, Optional, Sequence, Tuple


def knapsack_01(
    weights: Sequence[int],
    profits: Sequence[int],
    capacity: int,
) -> Tuple[int, List[int], List[List[int]]]:
    """Returns (max_profit, selected_item_indices, dp_table)."""
    # Validate input lengths and non-negativity constraints
    if len(weights) != len(profits):
        raise ValueError("weights and profits must have the same length")
    if capacity < 0:
        raise ValueError("capacity cannot be negative")
    if any(w < 0 for w in weights):
        raise ValueError("item weights cannot be negative")
    if any(p < 0 for p in profits):
        raise ValueError("item profits cannot be negative")

    n = len(weights)
    # dp[i][w] = max profit using first i items within capacity w (row 0 / col 0 stay 0)
    dp: List[List[int]] = [[0] * (capacity + 1) for _ in range(n + 1)]

    # Bottom-up transition: choose max of taking item i-1 or skipping it
    for i in range(1, n + 1):
        wi = weights[i - 1]
        pi = profits[i - 1]
        for w in range(capacity + 1):
            if wi <= w:
                dp[i][w] = max(pi + dp[i - 1][w - wi], dp[i - 1][w])
            else:
                dp[i][w] = dp[i - 1][w]

    # Reconstruct selected 0-based item indices
    selected: List[int] = []
    w = capacity
    for i in range(n, 0, -1):
        # Value change from row i-1 proves item i-1 was included at capacity w
        if dp[i][w] != dp[i - 1][w]:
            selected.append(i - 1)
            w -= weights[i - 1]
    selected.reverse()

    return dp[n][capacity], selected, dp


def knapsack(weights: Sequence[int], profits: Sequence[int], capacity: int) -> int:
    """Returns the maximum profit for the 0/1 Knapsack problem."""
    max_profit, _, _ = knapsack_01(weights, profits, capacity)
    return max_profit


def format_dp_table(
    dp: List[List[int]],
    weights: Sequence[int],
    profits: Sequence[int],
) -> List[str]:
    """Formats the (n + 1) x (W + 1) DP table as aligned rows."""
    if not dp:
        return []
    width = max(len(str(v)) for row in dp for v in row)
    width = max(width, 2)
    cap = len(dp[0]) - 1
    header = "  i (w,p)   | " + " ".join(f"{w:>{width}}" for w in range(cap + 1))
    sep = "  " + "-" * (len(header) - 2)
    lines = [header, sep]
    for i, row in enumerate(dp):
        label = "0 (-,-)  " if i == 0 else f"{i} ({weights[i-1]},{profits[i-1]})"
        vals = " ".join(f"{v:>{width}}" for v in row)
        lines.append(f"  {label:<9} | {vals}")
    return lines


def _brute_force_knapsack(
    weights: Sequence[int],
    profits: Sequence[int],
    capacity: int,
    idx: int = 0,
) -> int:
    # Exhaustive include/exclude recursion used as a reference oracle in self_check
    if idx == len(weights):
        return 0
    best = _brute_force_knapsack(weights, profits, capacity, idx + 1)
    if weights[idx] <= capacity:
        best = max(
            best,
            profits[idx]
            + _brute_force_knapsack(weights, profits, capacity - weights[idx], idx + 1),
        )
    return best


def demo() -> None:
    """Deterministic walkthrough of 0/1 Knapsack DP, item selection, and table."""
    print("=" * 55)
    print("  PRACTICAL 9(a): 0/1 KNAPSACK (DYNAMIC PROGRAMMING)")
    print("=" * 55)

    weights = [1, 3, 4, 5]
    profits = [1, 4, 5, 7]
    capacity = 7
    max_profit, selected, dp = knapsack_01(weights, profits, capacity)

    print("Weights        :", weights)
    print("Profits        :", profits)
    print("Capacity       :", capacity)
    print("Maximum Profit :", max_profit)
    print(
        "Selected Items :",
        [(i, f"w={weights[i]}", f"p={profits[i]}") for i in selected],
    )
    print("\nDP Table:")
    for line in format_dp_table(dp, weights, profits):
        print(line)


def self_check() -> None:
    """Assert-based tests for edge cases, validation, and brute-force cross-check."""
    # Empty items, zero capacity, and zero-weight items
    assert knapsack_01([], [], 10)[:2] == (0, [])
    assert knapsack_01([2, 3], [5, 6], 0)[:2] == (0, [])
    assert knapsack_01([0, 2], [5, 10], 0)[:2] == (5, [0])
    assert knapsack_01([10], [100], 5)[:2] == (0, [])

    # Validation errors
    for args in [
        ([1, 2], [1], 5),
        ([1], [1], -1),
        ([-1], [5], 5),
        ([1], [-5], 5),
    ]:
        try:
            knapsack_01(*args)
            raise AssertionError(f"Expected ValueError for {args}")
        except ValueError:
            pass

    # Canonical case
    w = [1, 3, 4, 5]
    p = [1, 4, 5, 7]
    profit, chosen, _ = knapsack_01(w, p, 7)
    assert profit == 9 and chosen == [1, 2]
    assert sum(w[i] for i in chosen) <= 7
    assert sum(p[i] for i in chosen) == profit

    # Randomized cross-check against exhaustive recursion
    rng = random.Random(42)
    for _ in range(150):
        n = rng.randint(0, 9)
        rw = [rng.randint(0, 8) for _ in range(n)]
        rp = [rng.randint(0, 20) for _ in range(n)]
        cap = rng.randint(0, 20)
        dp_profit, sel, _ = knapsack_01(rw, rp, cap)
        bf_profit = _brute_force_knapsack(rw, rp, cap)
        assert dp_profit == bf_profit
        assert sum(rw[i] for i in sel) <= cap
        assert sum(rp[i] for i in sel) == dp_profit
        assert len(sel) == len(set(sel)) and sel == sorted(sel)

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


def _ask_int_list(prompt: str) -> Optional[List[int]]:
    raw = _ask(prompt)
    if not raw:
        return []
    try:
        return [int(t) for t in raw.replace(",", " ").split()]
    except ValueError:
        print("  Invalid input. Enter space-separated integers, e.g. 1 3 4 5")
        return None


def _ask_int(prompt: str) -> Optional[int]:
    raw = _ask(prompt)
    if not raw:
        print("  No value entered.")
        return None
    try:
        return int(raw)
    except ValueError:
        print("  Invalid input. Enter an integer.")
        return None


def menu() -> None:
    """Interactive 0/1 Knapsack menu; invalid input never raises."""
    options = [
        "Solve Custom 0/1 Knapsack",
        "Solve Sample Case",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ 0/1 KNAPSACK MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                weights = _ask_int_list("Enter item weights : ")
                if weights is None:
                    continue
                profits = _ask_int_list("Enter item profits : ")
                if profits is None:
                    continue
                cap = _ask_int("Enter capacity     : ")
                if cap is None:
                    continue
                try:
                    profit, chosen, dp = knapsack_01(weights, profits, cap)
                except ValueError as exc:
                    print(f"  Error: {exc}")
                    continue
                print(f"  Maximum Profit : {profit}")
                print(f"  Selected Items : {[(i, weights[i], profits[i]) for i in chosen]}")
                if cap <= 20 and len(weights) <= 12:
                    print("  DP Table:")
                    for line in format_dp_table(dp, weights, profits):
                        print(line)
            elif choice == "2":
                w, p, cap = [1, 3, 4, 5], [1, 4, 5, 7], 7
                profit, chosen, dp = knapsack_01(w, p, cap)
                print(f"  Weights={w}, Profits={p}, Capacity={cap}")
                print(f"  Maximum Profit : {profit}")
                print(f"  Selected Items : {[(i, w[i], p[i]) for i in chosen]}")
                for line in format_dp_table(dp, w, p):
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
    parser = argparse.ArgumentParser(description="Practical 9(a): 0/1 Knapsack DP")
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
