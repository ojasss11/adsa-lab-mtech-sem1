# Practical 7: String Matching Algorithms (Naive, Rabin-Karp, and KMP)

| Script | Implements |
|---|---|
| `7a_naive_string_matching.py` | Brute-force sliding window matching + comparison counter |
| `7b_rabin_karp.py` | Rolling hash ($d=256, q=101$) + spurious-hit verification |
| `7c_kmp_algorithm.py` | LPS failure table (`compute_lps`) + linear-time `kmp_search` |

## Aim
To implement and compare three exact string matching algorithms — **Naive**, **Rabin-Karp**, and **Knuth-Morris-Pratt (KMP)** — to find all occurrences (including overlapping matches) of a pattern $P$ of length $m$ inside a text $T$ of length $n$.

---

## 1. Concept

### Exact String Matching
Given text $T[0..n-1]$ and pattern $P[0..m-1]$, find every shift $i \in [0, n - m]$ such that $T[i..i+m-1] = P[0..m-1]$.

### Naive String Matching
Slides $P$ across every valid starting index $i$ in $T$ and checks characters left-to-right. On a mismatch, it discards partial progress and restarts at $i + 1$, leading to $O(nm)$ worst-case behavior on repetitive inputs like $T = \text{"AAAA...AB"}$, $P = \text{"AAAB"}$.

### Rabin-Karp Algorithm
Treats each $m$-character window as a base-$d$ integer modulo a prime $q$ ($d = 256, q = 101$):
- Computes the next window's hash in **$O(1)$** via **rolling hash**:
  $$t_{i+1} = \bigl(d \cdot (t_i - \text{ord}(T[i]) \cdot h) + \text{ord}(T[i+m])\bigr) \bmod q, \quad h = d^{m-1} \bmod q$$
- Only when $t_i = p$ does it verify $T[i..i+m-1] = P$ character-by-character. A hash match where the substrings actually differ is a **spurious hit**.

### Knuth-Morris-Pratt (KMP) Algorithm
Eliminates text backtracking completely by precomputing the **LPS (Longest Proper Prefix which is also a Suffix)** table for $P$:
- `lps[k]` is the length of the longest proper prefix of $P[0..k]$ that matches a suffix of $P[0..k]$.
- When a mismatch occurs at $P[j]$, $j$ falls back to `lps[j - 1]` instead of resetting $i$, guaranteeing $i$ never decreases.

---

## 2. Algorithms

### Naive: NAIVE-SEARCH(T, P)
1. If $m = 0$, return `[0, 1, ..., n]`; if $m > n$, return `[]`.
2. For $i = 0$ to $n - m$:
   - Match $j = 0, 1, \dots$ while $j < m$ and $T[i + j] == P[j]$.
   - If $j == m$, record match index $i$.

### Rabin-Karp: RABIN-KARP(T, P, d=256, q=101)
1. Precompute $h = d^{m-1} \bmod q$, pattern hash $p$, and initial text window hash $t_0$ in $O(m)$.
2. For $i = 0$ to $n - m$:
   - If $p == t_i$: check $T[i..i+m-1] == P$; if equal record $i$, else count a **spurious hit**.
   - If $i < n - m$: update $t_{i+1}$ from $t_i$ in $O(1)$ using the rolling-hash recurrence.

### KMP: COMPUTE-LPS(P) and KMP-SEARCH(T, P)
1. **COMPUTE-LPS(P)**:
   - Set `lps[0] = 0`, `length = 0`, `i = 1`.
   - While $i < m$:
     - If $P[i] == P[\text{length}]$: increment `length`, set `lps[i] = length`, increment `i`.
     - Else if `length != 0`: fall back `length = lps[length - 1]` (do not increment `i`).
     - Else: set `lps[i] = 0`, increment `i`.
2. **KMP-SEARCH(T, P)**:
   - Maintain text index `i = 0`, pattern index `j = 0`.
   - While $i < n$:
     - If $T[i] == P[j]$: advance both `i += 1`, `j += 1`.
     - If $j == m$: record match `i - j` and reset `j = lps[j - 1]` (catches overlapping matches).
     - Else if $i < n$ and $T[i] \ne P[j]$: if `j != 0`, set `j = lps[j - 1]`; else advance `i += 1`.

---

## 3. Complexity

| Algorithm | Preprocessing Time | Matching Time (Average) | Matching Time (Worst) | Extra Space |
|---|---|---|---|---|
| **Naive** | $O(1)$ | $O(n + m)$ | $O((n - m + 1) \cdot m) = O(nm)$ | $O(1)$ |
| **Rabin-Karp** | $O(m)$ | $O(n + m)$ | $O(nm)$ (all spurious hits) | $O(1)$ |
| **KMP** | $O(m)$ | $O(n + m)$ | **$O(n + m)$** | $O(m)$ (`lps` array) |

---

## 4. Three-Way Comparison

| Aspect | Naive | Rabin-Karp | KMP |
|---|---|---|---|
| Preprocessing | None | Compute $h$ & initial hashes | Build `lps[0..m-1]` |
| Text pointer movement | Backtracks on mismatch | Advances 1 step/window | **Never backtracks** |
| Worst-case guarantee | $O(nm)$ | $O(nm)$ (hash collisions) | **$O(n + m)$ deterministic** |
| Extra memory | $O(1)$ | $O(1)$ | $O(m)$ |
| Best use case | Tiny texts / simple code | **Multi-pattern search**, 2D/plagiarism hashing | Single-pattern **worst-case** linear guarantee |

---

## 5. Dry Run

### KMP LPS Array Construction for `P = "ABABCABAB"` ($m = 9$)
| `i` | `P[i]` | `length` before | Match / Fallback | `lps[i]` | Meaning (`P[0..i]`) |
|---|---|---|---|---|---|
| 0 | `A` | 0 | Base case | **0** | `"A"` |
| 1 | `B` | 0 | `B != A` | **0** | `"AB"` |
| 2 | `A` | 0 | `A == P[0]` → `length=1` | **1** | `"ABA"` (`"A"`) |
| 3 | `B` | 1 | `B == P[1]` → `length=2` | **2** | `"ABAB"` (`"AB"`) |
| 4 | `C` | 2 | `C != P[2]` → `len=lps[1]=0`, `C != A` | **0** | `"ABABC"` |
| 5 | `A` | 0 | `A == P[0]` → `length=1` | **1** | `"ABABCA"` (`"A"`) |
| 6 | `B` | 1 | `B == P[1]` → `length=2` | **2** | `"ABABCAB"` (`"AB"`) |
| 7 | `A` | 2 | `A == P[2]` → `length=3` | **3** | `"ABABCABA"` (`"ABA"`) |
| 8 | `B` | 3 | `B == P[3]` → `length=4` | **4** | `"ABABCABAB"` (`"ABAB"`) |

`LPS = [0, 0, 1, 2, 0, 1, 2, 3, 4]`.

### Matching `P = "ABABCABAB"` in `T = "ABABDABACDABABCABAB"` ($n = 19$)
- **Naive**: tests shifts $0..10$, performs **29** character comparisons, finds match at **`[10]`**.
- **Rabin-Karp** ($d = 256, q = 101$): pattern hash = **`88`**, encounters **1 spurious hit** (rejected by `text[i:i+m] == pattern`), finds match at **`[10]`**.
- **KMP**: at `i=4` (`D != C`), jumps `j = lps[3] = 2` without moving `i` backward; completes match at **`[10]`** in linear time.

---

## 6. Viva Questions

1. **Why is the Naive algorithm $O(nm)$ in the worst case, and what is an example input?**
   When both text and pattern share long repeating prefixes before failing on the last character (e.g., $T = \text{"A"}^{1000}$, $P = \text{"A"}^{99}\text{"B"}$), every shift checks all $m$ characters before failing.
2. **What is a spurious hit in Rabin-Karp, and how is it handled?**
   A spurious hit occurs when the text window's hash equals the pattern's hash ($t_i \equiv p \pmod q$) even though the substrings differ. Rabin-Karp verifies `text[i:i+m] == pattern` explicitly on hash equality so false positives are never reported.
3. **Why should $q$ be a prime number (and reasonably large) in Rabin-Karp?**
   A prime modulus distributes polynomial hashes more uniformly across $[0, q - 1]$, minimizing spurious collisions and keeping expected time at $O(n + m)$.
4. **What does `lps[i]` represent in KMP, and why must it be a *proper* prefix?**
   `lps[i]` is the length of the longest proper prefix of `pattern[0..i]` that is also a suffix of `pattern[0..i]`. It must be *proper* (strictly shorter than `i + 1`), otherwise every string would trivially match itself and `j` would loop infinitely without advancing.
5. **How does KMP find overlapping matches like `"AA"` in `"AAAA"`?**
   When `j == m` (a full match at `i - m`), KMP records `i - m` and sets `j = lps[m - 1]` instead of `j = 0`, reusing the longest matched suffix so the next overlapping occurrence is detected cleanly.
6. **When would you choose Rabin-Karp over KMP despite KMP's better worst-case bound?**
   When searching for **multiple patterns simultaneously** (put all pattern hashes in a hash set and scan the text once) or doing 2D pattern / plagiarism fingerprinting, where rolling hashes generalize naturally.
