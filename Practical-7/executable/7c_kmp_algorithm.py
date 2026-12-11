"""Practical 7(c): Knuth-Morris-Pratt (KMP) String Matching.

Aim:
    Implement the Knuth-Morris-Pratt (KMP) string matching algorithm by
    precomputing the Longest Proper Prefix-Suffix (LPS) failure table so that
    text characters are never re-examined on mismatches.

Complexity (n = len(text), m = len(pattern)):
    compute_lps : O(m) time, O(m) space
    kmp_search  : O(n + m) worst-case time, O(m) auxiliary space

Usage:
    python 7c_kmp_algorithm.py           # self-check, then interactive menu
    python 7c_kmp_algorithm.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import List


def compute_lps(pattern: str) -> List[int]:
    """Builds the LPS (failure) array: lps[i] = longest proper prefix == suffix of pattern[:i+1]."""
    m = len(pattern)
    lps = [0] * m
    # length tracks the longest matched proper prefix-suffix for pattern[:i]
    length = 0
    i = 1

    while i < m:
        if pattern[i] == pattern[length]:
            # Current char extends the previous prefix-suffix match by 1
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            # Fallback to shorter border without advancing i (re-check pattern[i])
            length = lps[length - 1]
        else:
            # No proper prefix matches a suffix ending at i
            lps[i] = 0
            i += 1
    return lps


def kmp_search(text: str, pattern: str) -> List[int]:
    """Returns all starting indices where pattern occurs in text."""
    n = len(text)
    m = len(pattern)
    # Empty pattern matches at every boundary (0..n); longer pattern cannot fit
    if m == 0:
        return list(range(n + 1))
    if m > n:
        return []

    lps = compute_lps(pattern)
    positions: List[int] = []
    # i scans text strictly forward; j tracks matched prefix length in pattern
    i = 0
    j = 0

    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1

        if j == m:
            # Full match ending at i - 1; reuse lps[m-1] to catch overlapping matches
            positions.append(i - j)
            j = lps[j - 1]
        elif i < n and text[i] != pattern[j]:
            if j != 0:
                # Shift pattern via LPS fallback without moving text pointer i backward
                j = lps[j - 1]
            else:
                # Mismatch at pattern start: advance text pointer i by 1
                i += 1

    return positions


def highlight_matches(text: str, pattern: str, positions: List[int]) -> List[str]:
    """Returns lines displaying text with '^' markers under matched spans."""
    if not text:
        return [f"  Text   : {text!r}", f"  Matches: {positions}"]
    marks = [" "] * len(text)
    width = max(len(pattern), 1)
    for pos in positions:
        for k in range(pos, min(pos + width, len(text))):
            marks[k] = "^"
    return [
        f"  Text   : {text}",
        f"  Match  : {''.join(marks)}",
    ]


def _reference_search(text: str, pattern: str) -> List[int]:
    # Ground-truth helper using Python str.startswith for fuzz validation
    if not pattern:
        return list(range(len(text) + 1))
    return [
        i
        for i in range(len(text) - len(pattern) + 1)
        if text.startswith(pattern, i)
    ]


def demo() -> None:
    """Deterministic walkthrough of LPS table construction and KMP matching."""
    print("=" * 55)
    print("  PRACTICAL 7(c): KMP STRING MATCHING ALGORITHM")
    print("=" * 55)

    text = "ABABDABACDABABCABAB"
    pattern = "ABABCABAB"
    lps = compute_lps(pattern)
    positions = kmp_search(text, pattern)
    print(f"Text       : {text!r}")
    print(f"Pattern    : {pattern!r}")
    print(f"LPS table  : {lps}")
    print(f"Matches    : {positions}")
    for line in highlight_matches(text, pattern, positions):
        print(line)

    ov_text, ov_pat = "ABABABA", "ABA"
    print(
        f"\nOverlapping: text={ov_text!r}, pattern={ov_pat!r}, "
        f"LPS={compute_lps(ov_pat)} -> {kmp_search(ov_text, ov_pat)}"
    )


def self_check() -> None:
    """Assert-based tests for LPS table, overlaps, empties, and randomized fuzz."""
    assert compute_lps("") == []
    assert compute_lps("A") == [0]
    assert compute_lps("AAAA") == [0, 1, 2, 3]
    assert compute_lps("ABABCABAB") == [0, 0, 1, 2, 0, 1, 2, 3, 4]
    assert compute_lps("AABAACAABAA") == [0, 1, 0, 1, 2, 0, 1, 2, 3, 4, 5]

    assert kmp_search("ABABDABACDABABCABAB", "ABABCABAB") == [10]

    # Overlapping matches
    assert kmp_search("AAAA", "AA") == [0, 1, 2]
    assert kmp_search("ABABABA", "ABA") == [0, 2, 4]

    # Pattern longer than text & no-match
    assert kmp_search("AB", "ABC") == []
    assert kmp_search("ABCDEF", "XYZ") == []

    # Empty text / empty pattern edge cases
    assert kmp_search("", "") == [0]
    assert kmp_search("", "A") == []
    assert kmp_search("ABC", "") == [0, 1, 2, 3]

    # Randomized comparison against Python substring matching
    rng = random.Random(42)
    alphabet = "ABC"
    for _ in range(500):
        t_len = rng.randint(0, 30)
        p_len = rng.randint(0, 8)
        t = "".join(rng.choice(alphabet) for _ in range(t_len))
        p = "".join(rng.choice(alphabet) for _ in range(p_len))
        assert kmp_search(t, p) == _reference_search(t, p)

    print("\nSelf-check: all assertions passed")


# ============================================================
# INTERACTIVE MENU
# ============================================================

class _EndOfInput(Exception):
    """Raised when stdin is exhausted or the user presses Ctrl+C."""


def _ask(prompt: str, strip: bool = True) -> str:
    # Convert EOF/Ctrl+C into _EndOfInput for clean menu exit
    try:
        value = input(prompt)
        return value.strip() if strip else value
    except (EOFError, KeyboardInterrupt):
        raise _EndOfInput from None


def menu() -> None:
    """Interactive KMP String Matching menu; invalid input never raises."""
    options = [
        "Search Custom Text & Pattern",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ KMP ALGORITHM MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                text = _ask("Enter text   : ", strip=False)
                pattern = _ask("Enter pattern: ", strip=False)
                lps = compute_lps(pattern)
                positions = kmp_search(text, pattern)
                print(f"  LPS table  : {lps}")
                print(f"  Matches    : {positions}")
                if positions and pattern:
                    for line in highlight_matches(text, pattern, positions):
                        print(line)
                elif not positions:
                    print("  No match found.")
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
    # Parse --demo flag to support non-interactive execution
    parser = argparse.ArgumentParser(
        description="Practical 7(c): KMP String Matching"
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
