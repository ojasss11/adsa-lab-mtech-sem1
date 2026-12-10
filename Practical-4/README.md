# Practical 4 — B-Trees & B+ Trees

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img alt="Status" src="https://img.shields.io/badge/Status-Pending-yellow?style=for-the-badge"/>
  <img alt="CO" src="https://img.shields.io/badge/CO1-Tree%20Manipulation-6C3483?style=for-the-badge"/>
  <img alt="Course" src="https://img.shields.io/badge/03023401PC04-Lab-0B3D91?style=for-the-badge"/>
</p>

<p align="center">
  Multi-way search trees for disk-friendly indexes — <strong>B-Trees</strong> and <strong>B+ Trees</strong>.<br/>
  Course <code>03023401PC04</code> · Author <a href="https://github.com/liamdev07">LIAM · @liamdev07</a>
</p>

---

## 📌 Overview

Practical 4 targets **order-$m$ search trees** used in databases and filesystems. Unlike binary trees, each node holds many keys and children, minimizing height and I/O. A **B+ Tree** additionally keeps all records in a linked leaf level for sequential range scans.

<details>
<summary><strong>🎯 Planned Learning Objectives</strong></summary>
<br/>

1. Construct a B-Tree of given order $m$  
2. Implement insert with node splits and root growth  
3. Implement search / traversal across multi-way nodes  
4. Contrast B-Tree vs B+ Tree leaf organization  
5. Analyze height and fan-out vs binary balanced trees  

</details>

<details>
<summary><strong>📐 Design Notes (upcoming)</strong></summary>
<br/>

| Structure | Internal nodes | Leaves | Typical use |
| :--- | :--- | :--- | :--- |
| **B-Tree** | Keys + children | May hold records | General multi-way indexes |
| **B+ Tree** | Keys + children only | All records + sibling links | DB indexes, range queries |

Expected operations once implemented: `insert`, `search`, `delete` (optional), `display` / level-order dump.

</details>

---

## 📦 File Manifest

| Script | Data Structure | Interface | Core Operations | Status |
| :--- | :--- | :---: | :--- | :---: |
| `b_tree.py` | **B-Tree** | CLI / library | Insert · Search · Split · Display | ⏳ Planned |
| `b_plus_tree.py` | **B+ Tree** | CLI / library | Insert · Search · Leaf-link scan · Display | ⏳ Planned |
| `gui_app.py` | B / B+ Visualizer | Tkinter (optional) | Interactive insert & layout | ⏳ Planned |
| `README.md` | Docs | — | This scaffold | ✅ Present |

```text
Practical-4/
├── README.md           # This document (scaffold)
├── b_tree.py           # Planned
├── b_plus_tree.py      # Planned
└── gui_app.py          # Planned (optional)
```

> No Python implementation files are present yet — this folder is intentionally reserved for Practical 4 deliverables.

---

## 🚀 Setup & Run

**Prerequisites:** Python **3.x** · **Tkinter** (if a GUI lands)

```bash
# From repository root (commands activate once modules ship)
cd Practical-4

# Planned
python b_tree.py
python b_plus_tree.py
# python gui_app.py
```

<details>
<summary><strong>🗺️ Implementation Checklist</strong></summary>
<br/>

- [ ] `BTreeNode` / `BTree` with order parameter  
- [ ] Split on overflow; grow new root when needed  
- [ ] `BPlusTree` with leaf sibling links  
- [ ] Shared demo key sequence + complexity notes  
- [ ] Optional Tkinter visualizer  
- [ ] Viva Q&A section  

</details>

---

## 👤 Author & License

| | |
| :--- | :--- |
| **Author Name** | LIAM |
| **GitHub Username** | [`liamdev07`](https://github.com/liamdev07) |
| **GitHub Link** | [https://github.com/liamdev07](https://github.com/liamdev07) |
| **Badge** | [![Author](https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/liamdev07) |

Academic coursework for **03023401PC04** — Practical 4 (CO1). Authored by **LIAM** (`@liamdev07`). Scaffold reserved for upcoming B-Tree / B+ Tree modules.

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
</p>
