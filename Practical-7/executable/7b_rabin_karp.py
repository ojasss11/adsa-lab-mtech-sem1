"""Practical 7(b): Rabin-Karp String Matching.

Aim:
    Implement the Rabin-Karp rolling-hash string matching algorithm using base
    d = 256 and prime modulus q = 101, verifying candidate hash matches by
    exact substring comparison to reject spurious hash collisions.

Complexity (n = len(text), m = len(pattern)):
    search time : O(n + m) average/expected, O(n * m) worst-case (many spurious hits)
    space       : O(1) auxiliary space (excluding output match indices)

Usage:
    python 7b_rabin_karp.py           # self-check, then interactive menu
    python 7b_rabin_karp.py --demo    # demo + self-check, no input needed
"""

import argparse
import random
from typing import List, Tuple


def rabin_karp(text: str, pattern: str, d: int = 256, q: int = 101) -> List[int]:
    """Returns all starting indices where pattern occurs in text."""
    positions, _, _ = rabin_karp_details(text, pattern, d=d, q=q)
    return positions


def rabin_karp_details(
    text: str,
    pattern: str,
    d: int = 256,
    q: int = 101,
) -> Tuple[List[int], int, int]:
    """Returns (positions, pattern_hash, spurious_hits)."""
    n = len(text)
    m = len(pattern)
    # Empty pattern matches at every boundary (0..n)
    if m == 0:
        return list(range(n + 1)), 0, 0
    # Pattern cannot match if longer than text, though we still return its hash
    if m > n:
        p_hash = 0
        for ch in pattern:
            p_hash = (d * p_hash + ord(ch)) % q
        return [], p_hash, 0

    p_hash = 0
    t_hash = 0
    # Precompute h = d^(m-1) mod q for removing the leading character's weight
    h = pow(d, m - 1, q)

    # Initial polynomial hashes for pattern and first text window via Horner's rule
    for i in range(m):
        p_hash = (d * p_hash + ord(pattern[i])) % q
        t_hash = (d * t_hash + ord(text[i])) % q

    positions: List[int] = []
    spurious_hits = 0

    # Slide window across all n - m + 1 alignments
    for i in range(n - m + 1):
        # Matching hashes are necessary but not sufficient (modulo collisions)
        if p_hash == t_hash:
            # Exact slice check separates true matches from spurious hash collisions
            if text[i : i + m] == pattern:
                positions.append(i)
            else:
                spurious_hits += 1

        # Roll hash in O(1): drop leading char text[i]*h, shift by d, add text[i+m]
        if i < n - m:
            t_hash = (d * (t_hash - ord(text[i]) * h) + ord(text[i + m])) % q

    return positions, p_hash, spurious_hits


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
    """Deterministic walkthrough of Rabin-Karp rolling hash and spurious hits."""
    print("=" * 55)
    print("  PRACTICAL 7(b): RABIN-KARP ALGORITHM")
    print("=" * 55)

    text = "ABABDABACDABABCABAB"
    pattern = "ABABCABAB"
    positions, p_hash, spurious = rabin_karp_details(text, pattern)
    print(f"Text         : {text!r}")
    print(f"Pattern      : {pattern!r} (hash mod 101 = {p_hash})")
    print(f"Matches      : {positions} (spurious hits rejected = {spurious})")
    for line in highlight_matches(text, pattern, positions):
        print(line)

    # Demonstrate spurious-hit verification
    sp_text, sp_pat = "b,ab", "ab"
    sp_pos, sp_hash, sp_hits = rabin_karp_details(sp_text, sp_pat)
    print(
        f"\nSpurious-hit check: text={sp_text!r}, pattern={sp_pat!r} "
        f"(hash={sp_hash}) -> matches={sp_pos}, spurious_hits={sp_hits}"
    )


def self_check() -> None:
    """Assert-based tests for overlaps, spurious hits, empties, and randomized fuzz."""
    assert rabin_karp("ABABDABACDABABCABAB", "ABABCABAB") == [10]

    # Overlapping matches
    assert rabin_karp("AAAA", "AA") == [0, 1, 2]
    assert rabin_karp("ABABABA", "ABA") == [0, 2, 4]

    # Pattern longer than text & no-match
    assert rabin_karp("AB", "ABC") == []
    assert rabin_karp("ABCDEF", "XYZ") == []

    # Empty text / empty pattern edge cases
    assert rabin_karp("", "") == [0]
    assert rabin_karp("", "A") == []
    assert rabin_karp("ABC", "") == [0, 1, 2, 3]

    # Explicit spurious hash collision verification:
    # (256*98 + 44) % 101 == (256*97 + 98) % 101 == 84 ("b," collides with "ab")
    pos, p_hash, spurious = rabin_karp_details("b,ab", "ab")
    assert p_hash == 84 and spurious == 1 and pos == [2]

    # Randomized comparison against Python substring matching
    rng = random.Random(42)
    alphabet = "ABC"
    for _ in range(500):
        t_len = rng.randint(0, 30)
        p_len = rng.randint(0, 8)
        t = "".join(rng.choice(alphabet) for _ in range(t_len))
        p = "".join(rng.choice(alphabet) for _ in range(p_len))
        assert rabin_karp(t, p) == _reference_search(t, p)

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
    """Interactive Rabin-Karp menu; invalid input never raises."""
    options = [
        "Search Custom Text & Pattern",
        "Quick Demo",
        "Exit",
    ]
    try:
        while True:
            print("\n------ RABIN-KARP MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                text = _ask("Enter text   : ", strip=False)
                pattern = _ask("Enter pattern: ", strip=False)
                positions, p_hash, spurious = rabin_karp_details(text, pattern)
                print(f"  Pattern Hash (d=256, q=101): {p_hash}")
                print(f"  Matches      : {positions} (spurious hits rejected={spurious})")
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
        description="Practical 7(b): Rabin-Karp String Matching"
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
