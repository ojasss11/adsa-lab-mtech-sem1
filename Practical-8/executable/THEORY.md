# Practical 8: Greedy Algorithms — Kruskal's MST, Prim's MST, and Huffman Coding

| Script | Implements |
|---|---|
| `8a_kruskal_mst.py` | Kruskal's MST using Disjoint-Set (path compression + union by rank) |
| `8b_prim_mst.py` | Prim's MST using binary min-heap (`heapq`) over adjacency list |
| `8c_huffman_encoding.py` | Huffman tree, prefix-free code generation, lossless `encode` and `decode` |

## Aim
To implement classic **greedy algorithms** — **Kruskal's** and **Prim's** Minimum Spanning Tree (MST) algorithms on weighted undirected graphs, and **Huffman Encoding/Decoding** for optimal lossless prefix-free text compression.

---

## 1. Concept

### Greedy Choice & Minimum Spanning Tree (MST)
A **Spanning Tree** of a connected undirected graph $G = (V, E)$ is an acyclic subgraph connecting all $|V|$ vertices using exactly $|V| - 1$ edges. An **MST** minimizes the sum of edge weights. Both Kruskal and Prim rely on the **Cut Property**: for any partition of $V$ into $(S, V \setminus S)$, a minimum-weight edge crossing the cut is always safe to include in an MST.

### Kruskal's Algorithm (Edge-Centric)
Sorts all edges by weight and greedily adds the lightest edge that connects two previously separate components, detected in near-$O(1)$ amortized time via **Disjoint-Set (Union-Find)** with path compression and union by rank.

### Prim's Algorithm (Vertex-Centric)
Starts from an arbitrary root vertex and grows a single connected tree one vertex at a time, using a min-heap to pick the cheapest edge linking the current tree to an unvisited vertex.

### Huffman Coding (Prefix-Free Compression)
Assigns variable-length binary codewords to characters based on frequency so that more frequent characters receive shorter codes and **no codeword is a prefix of another** (unambiguous decoding). Building a bottom-up binary tree by repeatedly merging the two lowest-frequency subtrees yields an optimal prefix code.

---

## 2. Algorithms

### Kruskal: KRUSKAL(vertices, edges)
1. Initialize Disjoint-Set (`parent[v] = v`, `rank[v] = 0`) for every vertex.
2. Sort edges in non-decreasing order of weight ($O(E \log E)$).
3. Initialize `mst = []`, `total_cost = 0`.
4. For `(u, v, weight)` in sorted edges:
   - If `find(u) != find(v)`: `union(u, v)`, append `(u, v, weight)` to `mst`, add `weight` to `total_cost`.
   - Stop early once `len(mst) == |V| - 1`.
5. If `len(mst) != |V| - 1`, raise `ValueError("Graph is disconnected")`.

### Prim: PRIM(graph, start)
1. If `graph` is empty, return `([], 0)`. Validate `start in graph` (`KeyError` if missing).
2. Initialize `visited = set()` and min-heap `[(0, start, None)]`.
3. While `min_heap` is non-empty:
   - Pop `(weight, vertex, parent)`. Skip if `vertex in visited`.
   - Mark `vertex` visited, add `weight` to `total_cost`, and record `(parent, vertex, weight)` if `parent is not None`.
   - For `(neighbor, edge_weight)` in `graph[vertex]`: if `neighbor not in visited`, push `(edge_weight, neighbor, vertex)`.
4. If `len(visited) != len(graph)`, raise `ValueError("Graph is disconnected")`.

### Huffman: BUILD-TREE, ENCODE, and DECODE
1. **Build Tree**: Count character frequencies `Counter(text)`. Push `(freq, tie, leaf)` for each unique symbol into a min-heap. While `len(heap) > 1`, pop the two smallest nodes `left` and `right`, create internal node with `freq = left.freq + right.freq`, and push back.
2. **Generate Codes**: Traverse root-to-leaf (`'0'` left, `'1'` right). If the input has only **1 unique symbol**, assign code `"0"` directly.
3. **Encode**: Concatenate `codes[ch]` for every character in `text`.
4. **Decode**: Scan bits left-to-right (accumulating into a buffer or walking the Huffman tree) and emit the matching character whenever a valid codeword completes; raise `ValueError` on invalid bits or truncated tails.

---

## 3. Complexity

| Algorithm | Time Complexity | Space Complexity | Notes |
|---|---|---|---|
| **Kruskal's MST** | $O(E \log E) = O(E \log V)$ | $O(V + E)$ | Dominated by sorting $E$ edges; Union-Find is $O(E \alpha(V))$ |
| **Prim's MST** (binary heap) | $O((V + E) \log V)$ | $O(V + E)$ | $O(E + V \log V)$ with Fibonacci heap; $O(V^2)$ with matrix |
| **Huffman Build + Codes** | $O(n + k \log k)$ | $O(k)$ | $n = \text{len}(text)$, $k = \text{unique symbols} \le n$ |
| **Huffman Encode / Decode** | $O(n)$ / $O(B)$ | $O(B)$ | $B = \text{total encoded bits} \le n \cdot k$ |

---

## 4. Kruskal vs Prim Comparison

| Aspect | Kruskal's Algorithm | Prim's Algorithm |
|---|---|---|
| Strategy | Edge-centric (merges forest components) | Vertex-centric (grows a single tree) |
| Primary data structure | Sorted edge list + **Disjoint-Set (DSU)** | Adjacency list + **Min-Heap** |
| Intermediate state | Forest of disconnected trees until end | Always a single connected tree |
| Graph density preference | **Sparse graphs** ($E \approx V$) | **Dense graphs** ($E \approx V^2$) |
| Disconnected graph detection | `len(mst) < V - 1` after scanning all edges | `len(visited) < V` when heap empties |
| Output determinism | Depends on tie-breaking in edge sort | Depends on starting vertex & heap tie-break |

---

## 5. Dry Run

### Kruskal & Prim on 4-vertex graph: `(0,1,10), (0,2,6), (0,3,5), (1,3,15), (2,3,4)`
- **Kruskal** sorts edges: `(2,3,4)`, `(0,3,5)`, `(0,2,6)`, `(0,1,10)`, `(1,3,15)`:
  1. Pick `(2, 3, 4)` → `{2,3}` merged (cost `4`).
  2. Pick `(0, 3, 5)` → `{0,2,3}` merged (cost `9`).
  3. Skip `(0, 2, 6)` → already connected (`find(0) == find(2)`).
  4. Pick `(0, 1, 10)` → `{0,1,2,3}` merged (cost **`19`**, $3 = V - 1$ edges).
- **Prim** starting at `0`:
  1. Visit `0` → push `(5, 3)`, `(6, 2)`, `(10, 1)`.
  2. Pop `(5, 3)` → add `(0, 3, 5)`; push `(4, 2)` from `3`.
  3. Pop `(4, 2)` → add `(3, 2, 4)`.
  4. Pop `(6, 2)` → `2` already visited, skip.
  5. Pop `(10, 1)` → add `(0, 1, 10)`. Total cost = **`19`**.

### Huffman on `"HUFFMAN ENCODING"` (16 chars = 128 bits in 8-bit ASCII)
- Frequencies: `N:3, F:2`, and `H, U, M, A, ' ', E, C, O, D, I, G` each appear `1` time.
- `'N'`, `'F'`, and `'U'` receive **3-bit** codes (`111`, `001`, `000`); the remaining 10 symbols receive **4-bit** codes.
- Total encoded length = $3(3) + 2(3) + 1(3) + 10(4) = \mathbf{58\text{ bits}}$ vs **128 bits** (**54.7% space saved**), and `decode(encoded, codes)` recovers `"HUFFMAN ENCODING"` losslessly.

---

## 6. Viva Questions

1. **Why does a Minimum Spanning Tree of a connected graph with $V$ vertices always have $V - 1$ edges?**
   Any connected acyclic graph (tree) on $V$ vertices has exactly $V - 1$ edges; fewer leaves it disconnected, and more creates a cycle whose heaviest edge can be removed to lower or preserve weight.
2. **How do path compression and union by rank improve Kruskal's Disjoint-Set?**
   Union by rank keeps tree height $O(\log V)$, and path compression flattens parent pointers on `find()`, reducing the amortized cost per DSU operation to $O(\alpha(V))$ (inverse Ackermann, effectively constant).
3. **Why is Prim's algorithm preferred for dense graphs while Kruskal's is preferred for sparse graphs?**
   Kruskal must sort all $E$ edges in $O(E \log E)$ time; when $E = \Theta(V^2)$, sorting is slower than Prim's $O(V^2)$ array-based or $O((V + E) \log V)$ heap-based traversal. Conversely, for sparse graphs ($E \approx V$), Kruskal runs in $O(V \log V)$ with low constant overhead.
4. **Can Kruskal's and Prim's algorithms handle negative edge weights?**
   Yes! Unlike Dijkstra's shortest path, MST cost adds across a fixed number ($V - 1$) of edges and both algorithms remain optimal even with negative edge weights.
5. **What does "prefix-free code" mean, and why is it essential for Huffman decoding?**
   No valid codeword is a prefix of any other codeword. This makes the encoded bitstring uniquely decodable in a single left-to-right pass without needing delimiter bits between symbols.
6. **How must Huffman encoding handle a string with only one unique character (e.g., `"AAAA"`)?**
   A 1-node tree has no branches, so an empty prefix `""` would encode every character to `""` and lose string length. Assigning `"0"` to that single symbol encodes `"AAAA"` as `"0000"` and allows exact lossless decoding.
