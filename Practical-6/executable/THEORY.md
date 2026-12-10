# Practical 6: Graph Traversals (DFS, BFS) and Dijkstra's Shortest Path

| Script | Implements |
|---|---|
| `6a_dfs_traversal.py` | Adjacency-list Graph: DFS from a start vertex + full component-wise DFS |
| `6b_bfs_traversal.py` | Adjacency-list Graph: BFS, hop distances + full component-wise BFS |
| `6c_dijkstra_shortest_path.py` | WeightedGraph: Dijkstra with min-heap, path reconstruction, negative-weight guard |

## Aim
To implement fundamental graph algorithms using an adjacency-list representation — **Depth-First Search (DFS)**, **Breadth-First Search (BFS)**, and **Dijkstra's Single-Source Shortest Path** — handling disconnected components, missing vertices, and path reconstruction cleanly.

---

## 1. Concept

### Adjacency List Representation
A graph $G = (V, E)$ stores for each vertex $u \in V$ a list of adjacent neighbors (or `(neighbor, weight)` pairs for weighted graphs). Compared to a $V \times V$ adjacency matrix, it uses $O(V + E)$ space and iterates only over existing incident edges.

### Depth-First Search (DFS)
DFS explores as deep as possible along each branch before backtracking (using recursion / an explicit stack) and tracks a `visited` set to avoid infinite loops on cycles. For disconnected graphs, an outer loop restarts DFS from every unvisited vertex.

### Breadth-First Search (BFS)
BFS explores vertices level by level in order of hop distance from `start` using a FIFO queue (`collections.deque`). Marking each vertex `visited` upon **enqueue** (not dequeue) guarantees it enters the queue at most once and discovers unweighted shortest paths.

### Dijkstra's Shortest Path
For graphs with **non-negative edge weights** ($w(u, v) \ge 0$), Dijkstra's algorithm maintains tentative shortest distances `dist[v]` (initialized to $\infty$, `dist[source] = 0`) and a `parent[v]` map. A min-heap repeatedly extracts the unfinalized vertex $u$ with the smallest `dist[u]` and **relaxes** outgoing edges $(u, v)$: if $\text{dist}[u] + w(u, v) < \text{dist}[v]$, update `dist[v]` and `parent[v] = u`.

---

## 2. Algorithms

### DFS(start) and DFS-ALL()
1. Validate `start in adj`; raise `KeyError` if absent.
2. `DFS-UTIL(u, visited, order)`:
   - Mark `u` in `visited` and append `u` to `order`.
   - For each `neighbour` in `adj[u]`: if `neighbour not in visited`, recurse `DFS-UTIL(neighbour, visited, order)`.
3. For disconnected graphs (`dfs_all`), iterate through all vertices (starting with `start` if given) and launch `DFS-UTIL` whenever a vertex is still unvisited.

### BFS(start) and BFS-ALL()
1. Validate `start in adj`; raise `KeyError` if absent.
2. Initialize `visited = {start}` and `queue = deque([start])`.
3. While `queue` is non-empty:
   - Pop `u = queue.popleft()` and append `u` to `order`.
   - For each `neighbour` in `adj[u]`: if `neighbour not in visited`, add it to `visited` and `queue.append(neighbour)`.
4. For disconnected graphs (`bfs_all`), repeat from each unvisited vertex to collect every connected component.

### DIJKSTRA(source) & RECONSTRUCT-PATH(parent, source, target)
1. Validate `source in adj` (else `KeyError`) and ensure all weights $\ge 0$ (else `ValueError`).
2. Set `dist[v] = inf`, `parent[v] = None` for all $v \in V$; set `dist[source] = 0`; push `(0, source)` onto min-heap `pq`.
3. While `pq` is non-empty:
   - Pop `(cur_dist, u)`. If `cur_dist > dist[u]`, skip stale entry.
   - For `(v, w)` in `adj[u]`: if `cur_dist + w < dist[v]`, update `dist[v] = cur_dist + w`, `parent[v] = u`, and push `(dist[v], v)`.
4. `reconstruct_path(parent, source, target)`: if `dist[target]` is $\infty$ (`parent[target] is None` for `target != source`), return `None`; else walk backward via `parent` from `target` to `source` and reverse.

---

## 3. Complexity

| Algorithm | Time Complexity (Adjacency List) | Auxiliary Space | Graph Requirement |
|---|---|---|---|
| **DFS** | $O(V + E)$ | $O(V)$ (`visited` + call stack) | Any directed / undirected graph |
| **BFS** | $O(V + E)$ | $O(V)$ (`visited` + FIFO queue) | Any graph (unweighted shortest paths) |
| **Dijkstra** (binary heap) | $O((V + E) \log V)$ | $O(V)$ (`dist`, `parent`, heap) | **Non-negative edge weights** ($w \ge 0$) |

*(With an adjacency matrix, all three drop to $\Omega(V^2)$ time because every row of $V$ entries is scanned.)*

---

## 4. DFS vs BFS Comparison

| Aspect | Depth-First Search (DFS) | Breadth-First Search (BFS) |
|---|---|---|
| Frontier data structure | Call stack / explicit LIFO stack | FIFO queue (`deque`) |
| Exploration order | Deep along one path, then backtracks | Level-by-level by distance from source |
| Shortest path (unweighted) | **No** | **Yes** (minimum edge count) |
| Typical space on wide graphs | $O(\text{depth})$ (smaller on shallow/wide trees) | $O(\text{width})$ (stores entire level) |
| Typical space on deep paths | $O(V)$ (risks recursion limit) | $O(1)$–$O(V)$ iterative |
| Classic applications | Cycle detection, topological sort, SCCs, mazes | Shortest hops, bipartite check, level-order, web crawling |

---

## 5. Dry Run

### DFS & BFS on `[(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]` from `0`
- **DFS** dives left-first: `0 → 1 → 3` (backtrack) `→ 4` (backtrack) `→ 2 → 5` (backtrack) `→ 6` → **`[0, 1, 3, 4, 2, 5, 6]`**.
- **BFS** visits level 0 (`0`), level 1 (`1, 2`), level 2 (`3, 4, 5, 6`) → **`[0, 1, 2, 3, 4, 5, 6]`**.

### Dijkstra on `[(0,1,4), (0,2,2), (1,2,1), (1,3,5), (2,3,8), (2,4,10), (3,4,2)]` from `0`
| Step | Popped `(dist, u)` | Updates (`dist[v]`, `parent[v]`) |
|---|---|---|
| Init | — | `dist[0]=0`, others `∞` |
| 1 | `(0, 0)` | `1: (4, p=0)`, `2: (2, p=0)` |
| 2 | `(2, 2)` | `1: (3, p=2)` (improved!), `3: (10, p=2)`, `4: (12, p=2)` |
| 3 | `(3, 1)` | `3: (8, p=1)` (improved!) |
| 4 | `(8, 3)` | `4: (10, p=3)` (improved!) |
| 5 | `(10, 4)` | No further improvements |

Result from `0`: `0: 0 [0]`, `1: 3 [0, 2, 1]`, `2: 2 [0, 2]`, `3: 8 [0, 2, 1, 3]`, `4: 10 [0, 2, 1, 3, 4]`.

---

## 6. Viva Questions

1. **Why is the time complexity of DFS and BFS $O(V + E)$ with an adjacency list?**
   Every vertex is visited and popped/entered at most once ($O(V)$), and every vertex's adjacency list is scanned once (checking each edge once in directed graphs or twice in undirected graphs: $O(E)$).
2. **Why must BFS mark a vertex as `visited` when enqueueing rather than when dequeueing?**
   If a vertex is marked only when popped, multiple neighbors at the same level can enqueue the same vertex repeatedly before it is popped, wasting time and memory.
3. **How do DFS and BFS handle disconnected graphs?**
   A single call from `start` visits only `start`'s connected component. Running an outer loop over all vertices in the graph (calling DFS/BFS on any still-unvisited vertex) covers every component.
4. **Why does Dijkstra's algorithm fail on negative edge weights?**
   Dijkstra greedily assumes that once a vertex $u$ is popped with the minimum tentative distance, no later path can shorten `dist[u]`. A negative edge elsewhere could later reduce a path through $u$ after $u$ was already finalized (use Bellman-Ford instead).
5. **Why does our Dijkstra implementation use lazy deletion (`if cur_dist > distance[u]: continue`) with `heapq`?**
   Python's `heapq` has no $O(\log V)$ `decrease_key`. Pushing an updated `(new_dist, v)` pair and skipping outdated entries upon pop keeps total complexity at $O((V + E) \log V)$ cleanly.
6. **What happens in Dijkstra if a vertex is unreachable from the source?**
   Its distance remains `math.inf` and its `parent` remains `None`, so `reconstruct_path` returns `None` instead of crashing or returning a broken path.
