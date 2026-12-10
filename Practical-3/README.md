# Practical 3 — Self-Balancing Trees

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img alt="GUI" src="https://img.shields.io/badge/GUI-Tkinter-2E86C1?style=for-the-badge"/>
  <img alt="Status" src="https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge"/>
  <img alt="CO" src="https://img.shields.io/badge/CO1-Tree%20Manipulation-6C3483?style=for-the-badge"/>
</p>

<p align="center">
  Production-grade <strong>AVL</strong> and <strong>Red-Black</strong> trees with a side-by-side Tkinter visualizer.<br/>
  Course <code>03023401PC04</code> · Author <a href="https://github.com/liamdev07">LIAM · @liamdev07</a>
</p>

---

## 📌 Overview

A plain BST degenerates to a linked list under sorted insertions ($O(n)$ search). **Self-balancing trees** restore structural invariants after every mutation so search, insert, and delete stay $O(\log n)$.

| Part | Module | Balancing Strategy |
| :---: | :--- | :--- |
| **A** | [`avl_tree.py`](avl_tree.py) | Height balance — rotate when $\lvert\mathrm{bf}\rvert > 1$ |
| **B** | [`red_black_tree.py`](red_black_tree.py) | Colour balance — recolour + rotate (5 RB properties) |
| **GUI** | [`practical3_gui.py`](practical3_gui.py) · [`gui_app.py`](gui_app.py) | Launcher selects AVL vs Red-Black; visualizer inserts live |

Canonical demo sequence shared by both cores:

```text
[10, 20, 30, 40, 50, 25]
```

<details>
<summary><strong>🌲 AVL Trees — Theory</strong></summary>
<br/>

An **AVL Tree** keeps every node’s balance factor within $\{-1, 0, +1\}$:

$$
\mathrm{bf}(v) = h(v.\mathrm{left}) - h(v.\mathrm{right})
$$

| Case | Repair |
| :--- | :--- |
| LL | Single right rotation |
| RR | Single left rotation |
| LR | Left then right (double) |
| RL | Right then left (double) |

Height bound ≈ $1.44\log_2(n+2)$ → prefer AVL for **read-heavy** workloads.

</details>

<details>
<summary><strong>🔴⚫ Red-Black Trees — Theory</strong></summary>
<br/>

Five core properties:

1. Every node is RED or BLACK  
2. Root is BLACK  
3. NIL leaves are BLACK  
4. No two consecutive RED nodes  
5. Equal black-height on every path to NIL  

New nodes insert RED; Case 1–3 fix-up restores invariants. Prefer Red-Black for **write-heavy** maps (fewer rotations; cheaper recolouring).

</details>

<details>
<summary><strong>📊 Comparative Performance</strong></summary>
<br/>

| Metric | Plain BST | AVL | Red-Black |
| :--- | :---: | :---: | :---: |
| Worst-case height | $O(n)$ | $O(\log n)$ | $O(\log n)$ |
| Search / Insert | $O(n)$ worst | $O(\log n)$ | $O(\log n)$ |
| Rotations / insert | 0 | ≤ 2 | ≤ 2 (often 0) |
| Extra per node | 2 pointers | +height | +color +parent |
| Best fit | Tiny demos | Read-heavy | Write-heavy |

**Empirical (sequence above):** AVL → **4** rotations · Red-Black → **2** rotations, **12** recolors.

</details>

---

## 📦 File Manifest

| Script | Data Structure | Interface | Core Operations | Link |
| :--- | :--- | :---: | :--- | :--- |
| `avl_tree.py` | **AVL Tree** | CLI / library | `insert` · LL/RR/LR/RL · `inorder` · `display` · `rotation_count` | [`avl_tree.py`](avl_tree.py) |
| `red_black_tree.py` | **Red-Black Tree** | CLI / library | `insert` · Case 1–3 fix-up · `black_height` · `inorder` · `display` | [`red_black_tree.py`](red_black_tree.py) |
| `practical3_gui.py` | **Launcher (run this)** | **Tkinter GUI** | Select AVL or Red-Black, then open the visualizer | [`practical3_gui.py`](practical3_gui.py) |
| `gui_app.py` | AVL + RB Visualizer | **Tkinter GUI** | Insert · live layout · mode switch (reused by the launcher) | [`gui_app.py`](gui_app.py) |
| `README.md` | Docs | — | This document | [`README.md`](README.md) |

```text
Practical-3/
├── practical3_gui.py     # ← the only file students run
├── README.md
├── avl_tree.py           # Part A — height-balanced BST
├── red_black_tree.py     # Part B — colour-balanced BST
└── gui_app.py            # Tkinter visualizer (imported by the launcher)
```

---

## 🚀 Setup & Run

**Prerequisites:** Python **3.x** (3.9+ recommended) · **Tkinter** · no third-party packages

```bash
# From repository root
cd Practical-3

# Single entry point — pick AVL or Red-Black in the GUI
python practical3_gui.py
```

> **Students should run only** `python practical3_gui.py`

The launcher titled **Practical 3 – Self-Balancing Trees** opens [`gui_app.py`](gui_app.py) with the selected mode. Tree logic stays in `avl_tree.py` / `red_black_tree.py`.

Optional (viva / teaching only): `python avl_tree.py` and `python red_black_tree.py` still print the canonical CLI demo `[10, 20, 30, 40, 50, 25]`.

<details>
<summary><strong>✅ Expected CLI Summaries</strong></summary>
<br/>

**AVL** (`[10, 20, 30, 40, 50, 25]`):

```text
Total rotations    : 4
Root data          : 30
Tree height        : 3
Balance factor     : 0
In-order traversal : [10, 20, 25, 30, 40, 50]
```

**Red-Black** (same sequence):

```text
Total rotations    : 2
Total recolors     : 12
Root key           : 20
Root color         : BLACK
Black-height       : 2
```

</details>

<details>
<summary><strong>📚 Import as a Library</strong></summary>
<br/>

```python
from avl_tree import AVLTree
from red_black_tree import RedBlackTree, BLACK

avl = AVLTree()
avl.insert(42)

rbt = RedBlackTree()
rbt.insert(42)
assert rbt.root.color == BLACK
```

</details>

<details>
<summary><strong>❓ Viva Quick Hits</strong></summary>
<br/>

1. Why does a plain BST fail on sorted input? → Degenerate spine, $O(n)$ search.  
2. When does AVL rotate? → $\lvert\mathrm{bf}\rvert > 1$.  
3. Name the five Red-Black properties.  
4. Read-heavy index → **AVL**; write-heavy map → **Red-Black**.  

</details>

---

## 👤 Author & License

| | |
| :--- | :--- |
| **Author Name** | LIAM |
| **GitHub Username** | [`liamdev07`](https://github.com/liamdev07) |
| **GitHub Link** | [https://github.com/liamdev07](https://github.com/liamdev07) |
| **Badge** | [![Author](https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/liamdev07) |

Academic coursework for **03023401PC04** — Practical 3 (CO1). Authored by **LIAM** (`@liamdev07`). Use for learning and viva preparation.

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
</p>
