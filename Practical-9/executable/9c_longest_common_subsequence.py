"""Practical 9(c): Longest Common Subsequence (LCS).

Aim:
    Compute the Longest Common Subsequence (LCS) of two strings X and Y using
    bottom-up 2D Dynamic Programming, reconstruct an actual LCS via DP table
    backtracking, and optionally display the DP length table.

Complexity (m = len(X), n = len(Y)):
    time  : O(m * n) DP table fill + O(m + n) reconstruction
    space : O(m * n) DP table

Usage:
    python 9c_longest_common_subsequence.py           # self-check, then interactive menu
    python 9c_longest_common_subsequence.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import List, Tuple


def lcs_with_table(x: str, y: str) -> Tuple[str, int, List[List[int]]]:
    """Returns (lcs_string, lcs_length, dp_table)."""
    m, n = len(x), len(y)
    # dp[i][j] = LCS length of prefixes x[:i] and y[:j] (row 0 / col 0 stay 0)
    dp: List[List[int]] = [[0] * (n + 1) for _ in range(m + 1)]

    # Bottom-up transition: match extends diagonal + 1; mismatch takes best neighbor
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                dp[i][j] = 1 + dp[i - 1][j - 1]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    # Reconstruct LCS from bottom-right to top-left
    i, j = m, n
    chars: List[str] = []
    while i > 0 and j > 0:
        # Matching characters come from a diagonal step; mismatches move toward larger prefix
        if x[i - 1] == y[j - 1]:
            chars.append(x[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    chars.reverse()

    seq = "".join(chars)
    return seq, dp[m][n], dp


def lcs(x: str, y: str) -> str:
    """Returns a Longest Common Subsequence of strings x and y."""
    seq, _, _ = lcs_with_table(x, y)
    return seq


def format_dp_table(x: str, y: str, dp: List[List[int]]) -> List[str]:
    """Formats the (m + 1) x (n + 1) LCS length table with string headers."""
    width = max(len(str(dp[-1][-1])), 2)
    header = "      | " + f"{'':>{width}} " + " ".join(f"{ch:>{width}}" for ch in y)
    sep = "  " + "-" * (len(header) - 2)
    lines = [header, sep]
    for i, row in enumerate(dp):
        row_ch = " " if i == 0 else x[i - 1]
        vals = " ".join(f"{v:>{width}}" for v in row)
        lines.append(f"   {row_ch}  | {vals}")
    return lines


def _is_subsequence(sub: str, target: str) -> bool:
    # Single-pass iterator verifies characters of sub appear in order inside target
    it = iter(target)
    return all(ch in it for ch in sub)


def _brute_force_lcs_len(x: str, y: str, i: int = 0, j: int = 0) -> int:
    # Exhaustive recursive oracle used in self_check
    if i == len(x) or j == len(y):
        return 0
    if x[i] == y[j]:
        return 1 + _brute_force_lcs_len(x, y, i + 1, j + 1)
    return max(
        _brute_force_lcs_len(x, y, i + 1, j),
        _brute_force_lcs_len(x, y, i, j + 1),
    )


def demo() -> None:
    """Deterministic walkthrough of LCS DP table and sequence reconstruction."""
    print("=" * 55)
    print("  PRACTICAL 9(c): LONGEST COMMON SUBSEQUENCE (LCS)")
    print("=" * 55)

    x, y = "AGGTAB", "GXTXAYB"
    seq, length, dp = lcs_with_table(x, y)
    print(f"String X : {x!r}")
    print(f"String Y : {y!r}")
    print(f"LCS      : {seq!r} (length={length})")
    print("\nDP Table:")
    for line in format_dp_table(x, y, dp):
        print(line)


def self_check() -> None:
    """Assert-based tests for empties, disjoints, identicals, and brute-force cross-check."""
    # Empty and disjoint strings
    assert lcs_with_table("", "")[:2] == ("", 0)
    assert lcs_with_table("ABC", "")[:2] == ("", 0)
    assert lcs_with_table("", "XYZ")[:2] == ("", 0)
    assert lcs_with_table("ABC", "XYZ")[:2] == ("", 0)

    # Identical and canonical strings
    assert lcs_with_table("ABCDEF", "ABCDEF")[:2] == ("ABCDEF", 6)
    seq, length, _ = lcs_with_table("AGGTAB", "GXTXAYB")
    assert seq == "GTAB" and length == 4
    assert _is_subsequence(seq, "AGGTAB") and _is_subsequence(seq, "GXTXAYB")

    # Randomized cross-check against recursive brute force
    rng = random.Random(42)
    alphabet = "ABC"
    for _ in range(120):
        lx, ly = rng.randint(0, 8), rng.randint(0, 8)
        sx = "".join(rng.choice(alphabet) for _ in range(lx))
        sy = "".join(rng.choice(alphabet) for _ in range(ly))
        dp_seq, dp_len, _ = lcs_with_table(sx, sy)
        bf_len = _brute_force_lcs_len(sx, sy)
        assert dp_len == bf_len == len(dp_seq)
        assert _is_subsequence(dp_seq, sx) and _is_subsequence(dp_seq, sy)

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str, strip: bool = True) -> str:
    try:
        val = input(prompt)
        return val.strip() if strip else val
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def menu() -> None:
    """Interactive LCS menu; invalid input never raises."""
    options = [
        "Compute LCS for Custom Strings",
        "Solve Sample Case",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ LONGEST COMMON SUBSEQUENCE MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                sx = _ask("Enter first string  X: ", strip=False)
                sy = _ask("Enter second string Y: ", strip=False)
                seq, length, dp = lcs_with_table(sx, sy)
                print(f"  LCS    : {seq!r}")
                print(f"  Length : {length}")
                if len(sx) <= 15 and len(sy) <= 15:
                    print("  DP Table:")
                    for line in format_dp_table(sx, sy, dp):
                        print(line)
            elif choice == "2":
                sx, sy = "AGGTAB", "GXTXAYB"
                seq, length, dp = lcs_with_table(sx, sy)
                print(f"  X={sx!r}, Y={sy!r}")
                print(f"  LCS={seq!r}, Length={length}")
                for line in format_dp_table(sx, sy, dp):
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
        description="Practical 9(c): Longest Common Subsequence DP"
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
