"""Practical 7(a): Naive String Matching.

Aim:
    Implement the Naive (brute-force sliding-window) string matching algorithm
    to locate all starting indices (including overlapping occurrences) of a
    pattern in a text, with visual match highlighting.

Complexity (n = len(text), m = len(pattern)):
    search time : O((n - m + 1) * m) = O(n * m) worst-case, O(n) typical
    space       : O(1) auxiliary space (excluding output match indices)

Usage:
    python 7a_naive_string_matching.py           # self-check, then interactive menu
    python 7a_naive_string_matching.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import List, Tuple


def naive_search(text: str, pattern: str) -> List[int]:
    """Returns all starting indices where pattern occurs in text."""
    positions, _ = naive_search_with_stats(text, pattern)
    return positions


def naive_search_with_stats(text: str, pattern: str) -> Tuple[List[int], int]:
    """Returns (match_positions, character_comparisons)."""
    n = len(text)
    m = len(pattern)
    # Empty pattern matches at every boundary (0..n); longer pattern cannot fit
    if m == 0:
        return list(range(n + 1)), 0
    if m > n:
        return [], 0

    positions: List[int] = []
    comparisons = 0
    # Slide window start i across every valid alignment [0 .. n - m]
    for i in range(n - m + 1):
        j = 0
        # Compare pattern[0..m-1] left-to-right against text[i..i+m-1]
        while j < m:
            comparisons += 1
            # Abort early on first mismatch and shift window by 1
            if text[i + j] != pattern[j]:
                break
            j += 1
        # All m characters matched without breaking
        if j == m:
            positions.append(i)
    return positions, comparisons


def highlight_matches(text: str, pattern: str, positions: List[int]) -> List[str]:
    """Returns lines displaying text with '^' markers under matched spans."""
    if not text:
        return [f"  Text   : {text!r}", f"  Matches: {positions}"]
    marks = [" "] * len(text)
    width = max(len(pattern), 1)
    # Mark every character index covered by any matched span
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
    """Deterministic walkthrough of Naive String Matching."""
    print("=" * 55)
    print("  PRACTICAL 7(a): NAIVE STRING MATCHING")
    print("=" * 55)

    text = "ABABDABACDABABCABAB"
    pattern = "ABABCABAB"
    positions, comps = naive_search_with_stats(text, pattern)
    print(f"Text       : {text!r}")
    print(f"Pattern    : {pattern!r}")
    print(f"Matches    : {positions} (comparisons={comps})")
    for line in highlight_matches(text, pattern, positions):
        print(line)

    ov_text, ov_pat = "ABABABA", "ABA"
    ov_pos = naive_search(ov_text, ov_pat)
    print(f"\nOverlapping: text={ov_text!r}, pattern={ov_pat!r} -> {ov_pos}")


def self_check() -> None:
    """Assert-based tests for overlaps, lengths, empties, and randomized fuzz."""
    assert naive_search("ABABDABACDABABCABAB", "ABABCABAB") == [10]

    # Overlapping matches
    assert naive_search("AAAA", "AA") == [0, 1, 2]
    assert naive_search("ABABABA", "ABA") == [0, 2, 4]

    # Pattern longer than text & no-match
    assert naive_search("AB", "ABC") == []
    assert naive_search("ABCDEF", "XYZ") == []

    # Empty text / empty pattern edge cases
    assert naive_search("", "") == [0]
    assert naive_search("", "A") == []
    assert naive_search("ABC", "") == [0, 1, 2, 3]

    # Randomized comparison against Python substring matching
    rng = random.Random(42)
    alphabet = "ABC"
    for _ in range(500):
        t_len = rng.randint(0, 30)
        p_len = rng.randint(0, 8)
        t = "".join(rng.choice(alphabet) for _ in range(t_len))
        p = "".join(rng.choice(alphabet) for _ in range(p_len))
        assert naive_search(t, p) == _reference_search(t, p)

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
    """Interactive Naive String Matching menu; invalid input never raises."""
    options = [
        "Search Custom Text & Pattern",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ NAIVE STRING MATCHING MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                text = _ask("Enter text   : ", strip=False)
                pattern = _ask("Enter pattern: ", strip=False)
                positions, comps = naive_search_with_stats(text, pattern)
                print(f"  Matches    : {positions} (comparisons={comps})")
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
        description="Practical 7(a): Naive String Matching"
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
