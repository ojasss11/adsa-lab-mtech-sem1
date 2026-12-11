"""Practical 8(c): Huffman Encoding and Decoding.

Aim:
    Implement lossless Huffman prefix-code compression (tree construction via
    min-heap, canonical code generation, encoding, and decoding), handling empty
    strings and single-unique-character strings (assigned code "0") cleanly.

Complexity (n = len(text), k = number of unique symbols):
    build tree / codes : O(n + k log k) time
    encode / decode    : O(n) / O(total_encoded_bits) time
    space              : O(k) tree nodes & code table, O(total_encoded_bits) output

Usage:
    python 8c_huffman_encoding.py           # self-check, then interactive menu
    python 8c_huffman_encoding.py --demo    # demo + self-check, no input needed
"""

import argparse
import heapq
import random
from collections import Counter
from typing import Dict, Optional, Tuple


class HuffmanNode:
    __slots__ = ("char", "freq", "left", "right")

    def __init__(
        self,
        freq: int,
        char: Optional[str] = None,
        left: Optional["HuffmanNode"] = None,
        right: Optional["HuffmanNode"] = None,
    ) -> None:
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right


def build_huffman_tree(text: str) -> Optional[HuffmanNode]:
    """Builds a Huffman tree for text; returns None for an empty string."""
    if not text:
        return None

    # Seed min-heap with leaf nodes; tie-breaker prevents comparing HuffmanNode instances
    frequency = Counter(text)
    heap = []
    tie = 0
    for char, freq in sorted(frequency.items()):
        heapq.heappush(heap, (freq, tie, HuffmanNode(freq=freq, char=char)))
        tie += 1

    # Greedily merge the two lowest-frequency subtrees until one root remains
    while len(heap) > 1:
        f1, _, left = heapq.heappop(heap)
        f2, _, right = heapq.heappop(heap)
        merged = HuffmanNode(freq=f1 + f2, left=left, right=right)
        heapq.heappush(heap, (f1 + f2, tie, merged))
        tie += 1

    return heap[0][2]


def huffman_codes(text: str) -> Dict[str, str]:
    """Returns a prefix-free {char: bitstring} table for text."""
    root = build_huffman_tree(text)
    if root is None:
        return {}

    codes: Dict[str, str] = {}

    # Traverse tree: '0' for left edge, '1' for right edge; single-char tree gets "0"
    def walk(node: HuffmanNode, prefix: str) -> None:
        if node.char is not None:
            codes[node.char] = prefix or "0"
            return
        assert node.left is not None and node.right is not None
        walk(node.left, prefix + "0")
        walk(node.right, prefix + "1")

    walk(root, "")
    return codes


def encode(text: str, codes: Optional[Dict[str, str]] = None) -> Tuple[str, Dict[str, str]]:
    """Encodes text into a bitstring and returns (bitstring, code_table)."""
    if not text:
        return "", {}
    table = codes if codes is not None else huffman_codes(text)
    # Ensure every symbol in text has a defined codeword before concatenating bits
    for ch in text:
        if ch not in table:
            raise ValueError(f"Character {ch!r} missing from Huffman code table")
    return "".join(table[ch] for ch in text), table


def decode(encoded: str, codes: Dict[str, str]) -> str:
    """Decodes a Huffman bitstring using the prefix-free code table."""
    if not encoded:
        return ""
    if not codes:
        raise ValueError("Cannot decode non-empty bitstream with empty code table")

    # Invert code table so prefix-free bit chunks resolve uniquely as they complete
    reverse = {code: ch for ch, code in codes.items()}
    out = []
    buf = []
    for bit in encoded:
        if bit not in ("0", "1"):
            raise ValueError(f"Invalid bit {bit!r} in bitstream; expected '0' or '1'")
        buf.append(bit)
        key = "".join(buf)
        if key in reverse:
            out.append(reverse[key])
            buf.clear()

    # Unmatched trailing bits indicate a truncated or malformed bitstream
    if buf:
        raise ValueError("Invalid or truncated Huffman bitstream")
    return "".join(out)


def compression_stats(text: str, encoded: str) -> Tuple[int, int, float]:
    """Returns (original_8bit_size, compressed_bits, space_saved_percent)."""
    orig_bits = len(text) * 8
    comp_bits = len(encoded)
    saved = (1.0 - comp_bits / orig_bits) * 100.0 if orig_bits > 0 else 0.0
    return orig_bits, comp_bits, saved


def _assert_prefix_free(codes: Dict[str, str]) -> None:
    code_list = sorted(codes.values(), key=len)
    for i, c1 in enumerate(code_list):
        for c2 in code_list[i + 1 :]:
            assert not c2.startswith(c1), f"Prefix violation: {c1!r} prefixes {c2!r}"


def demo() -> None:
    """Deterministic walkthrough of Huffman coding, decoding, and compression ratio."""
    print("=" * 55)
    print("  PRACTICAL 8(c): HUFFMAN ENCODING & DECODING")
    print("=" * 55)

    text = "HUFFMAN ENCODING"
    encoded, codes = encode(text)
    decoded = decode(encoded, codes)
    orig_bits, comp_bits, saved = compression_stats(text, encoded)

    print(f"Input Text   : {text!r}")
    print("Huffman Codes:")
    for ch in sorted(codes, key=lambda c: (len(codes[c]), c)):
        print(f"  {ch!r} : {codes[ch]}")
    print(f"Encoded Bits : {encoded}")
    print(f"Decoded Text : {decoded!r}")
    print(f"Compression  : {comp_bits}/{orig_bits} bits ({saved:.1f}% saved vs 8-bit ASCII)")

    # Single unique character showcase
    single = "AAAA"
    s_enc, s_codes = encode(single)
    print(
        f"\nSingle-char  : {single!r} -> codes={s_codes}, "
        f"encoded={s_enc!r}, decoded={decode(s_enc, s_codes)!r}"
    )


def self_check() -> None:
    """Assert-based tests for empty, single-char, prefix-free, invalid, and random texts."""
    # Empty string
    assert huffman_codes("") == {}
    assert encode("") == ("", {})
    assert decode("", {}) == ""

    # Single unique character gets code "0" and decodes losslessly
    for s in ("A", "ZZZZZZ"):
        bits, codes = encode(s)
        assert codes == {s[0]: "0"}
        assert bits == "0" * len(s)
        _assert_prefix_free(codes)
        assert decode(bits, codes) == s

    # Canonical sample
    sample = "HUFFMAN ENCODING"
    bits, codes = encode(sample)
    _assert_prefix_free(codes)
    assert decode(bits, codes) == sample
    assert len(bits) < len(sample) * 8

    # Invalid / truncated bitstream rejection
    try:
        decode("0102", codes)
        raise AssertionError("Non-binary character must raise ValueError")
    except ValueError:
        pass
    try:
        decode("11", {"A": "0", "B": "10"})
        raise AssertionError("Truncated bitstream must raise ValueError")
    except ValueError:
        pass

    # Randomized lossless round-trip & prefix-free property across varied alphabets
    rng = random.Random(42)
    for _ in range(200):
        alpha_size = rng.randint(1, 16)
        alphabet = [chr(ord("a") + i) for i in range(alpha_size)]
        length = rng.randint(1, 80)
        msg = "".join(rng.choice(alphabet) for _ in range(length))
        enc, tbl = encode(msg)
        _assert_prefix_free(tbl)
        assert decode(enc, tbl) == msg
        # Higher-frequency characters never get longer codes than lower-frequency ones
        freq = Counter(msg)
        for c1, f1 in freq.items():
            for c2, f2 in freq.items():
                if f1 > f2:
                    assert len(tbl[c1]) <= len(tbl[c2])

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
    """Interactive Huffman Coding menu; invalid input never raises."""
    options = [
        "Encode & Decode Custom Text",
        "Decode Bitstream (using last code table)",
        "Quick Demo",
        "Exit",
    ]
    last_codes: Dict[str, str] = {}
    try:
        while True:
            print("\n------ HUFFMAN ENCODING MENU ------")
            for number, label in enumerate(options, start=1):
                print(f"  {number}. {label}")
            choice = _ask(f"Enter choice (1-{len(options)}): ")
            if choice == "1":
                text = _ask("Enter text to encode: ", strip=False)
                if not text:
                    print("  Empty string: codes={}, encoded='', decoded=''")
                    last_codes = {}
                    continue
                encoded, codes = encode(text)
                last_codes = codes
                decoded = decode(encoded, codes)
                orig_bits, comp_bits, saved = compression_stats(text, encoded)
                print("  Huffman Codes:")
                for ch in sorted(codes, key=lambda c: (len(codes[c]), c)):
                    print(f"    {ch!r} : {codes[ch]}")
                print(f"  Encoded     : {encoded}")
                print(f"  Decoded     : {decoded!r}")
                print(f"  Compression : {comp_bits}/{orig_bits} bits ({saved:.1f}% saved)")
            elif choice == "2":
                if not last_codes:
                    print("  No code table yet. Encode some text first (Option 1).")
                    continue
                bits = _ask("Enter bitstring (0/1): ")
                try:
                    print(f"  Decoded: {decode(bits, last_codes)!r}")
                except ValueError as exc:
                    print(f"  Decode error: {exc}")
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
    parser = argparse.ArgumentParser(description="Practical 8(c): Huffman Encoding")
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
