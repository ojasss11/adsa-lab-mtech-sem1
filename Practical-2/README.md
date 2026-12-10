# Practical 2 — BST & Threaded Trees

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img alt="GUI" src="https://img.shields.io/badge/GUI-Tkinter-2E86C1?style=for-the-badge"/>
  <img alt="Status" src="https://img.shields.io/badge/Status-Implemented-0E8A16?style=for-the-badge"/>
  <img alt="CO" src="https://img.shields.io/badge/CO1-Tree%20Manipulation-6C3483?style=for-the-badge"/>
</p>

<p align="center">
  <strong>Binary Search Trees</strong> and <strong>Right Single-Threaded BSTs</strong> with animated Tkinter visualizers.<br/>
  Course <code>03023401PC04</code> · Author <a href="https://github.com/liamdev07">LIAM · @liamdev07</a>
</p>

---

## 📌 Overview

Practical 2 advances from linear ADTs to hierarchical search structures. A classic **BST** maintains the left &lt; key &lt; right invariant; a **Right Single-Threaded BST** reuses empty right pointers as **threads** to inorder successors, enabling **O(1)**-extra-space inorder traversal without recursion or an explicit stack.

<details>
<summary><strong>🎯 Learning Objectives</strong></summary>
<br/>

1. Implement BST insert, search, and traversals  
2. Understand right-threading and the `is_right_thread` flag  
3. Perform inorder traversal via threads (no recursion / no stack)  
4. Visualize child edges vs thread edges in Tkinter  
5. Map operations to viva checklists (Insert · Inorder · Display · Exit)  

</details>

<details>
<summary><strong>🧵 What Is a Right Thread?</strong></summary>
<br/>

When a node has **no real right child**, its unused `right` pointer becomes a **thread** to its **inorder successor**. The boolean `is_right_thread` distinguishes:

| `is_right_thread` | Meaning of `right` |
| :--- | :--- |
| `False` | Real **right child** — safe to descend |
| `True` | **Thread** to successor — do not treat as a child |

</details>

<details>
<summary><strong>📐 Complexity Snapshot</strong></summary>
<br/>

| Operation | Time | Extra Space | Notes |
| :--- | :---: | :---: | :--- |
| Insert | O(h) | O(1) | `h` = tree height |
| Search | O(h) | O(1) | Stops at right threads on TBST |
| Inorder (threaded) | O(n) | O(1) | Threads replace the stack |
| Display | O(n) | O(n) string | Walks real structure only |

</details>

---

## 📦 File Manifest

| Script | Data Structure | Interface | Core Operations | Link |
| :--- | :--- | :---: | :--- | :--- |
| `practical2_gui.py` | **Launcher (run this)** | **Tkinter GUI** | Pick BST or Right-Threaded BST | [`practical2_gui.py`](practical2_gui.py) |
| `bst.py` | **Binary Search Tree** | **Tkinter GUI** | Insert · Search · Traversals · Display · animated layout | [`bst.py`](bst.py) |
| `threaded_bst.py` | **Right Single-Threaded BST** | **Tkinter GUI** | Insert · Threaded Inorder · Display · Exit | [`threaded_bst.py`](threaded_bst.py) |
| `README.md` | Docs | — | This document | [`README.md`](README.md) |

```text
Practical-2/
├── practical2_gui.py   # ← the only file students run
├── README.md
├── bst.py              # Classic BST + visualizer
└── threaded_bst.py     # Right-Threaded BST + visualizer
```

### Operation Map

| Button / Action | `bst.py` | `threaded_bst.py` |
| :--- | :---: | :---: |
| Insert key | ✅ | ✅ |
| Search | ✅ | ✅ (helper) |
| Inorder traversal | ✅ | ✅ (follows threads) |
| Display structure | ✅ | ✅ (`[CHILD]` / `[THREAD]`) |
| Exit | ✅ | ✅ |

---

## 🚀 Setup & Run

**Prerequisites:** Python **3.x** (3.9+ recommended) · **Tkinter**

```bash
# From repository root
cd Practical-2

# Single entry point — pick BST or Threaded BST in the GUI
python practical2_gui.py
```

> **Students should run only** `python practical2_gui.py`

The launcher titled **Practical 2 – BST & Threaded Trees** opens the original visualizer from `bst.py` or `threaded_bst.py` (those modules stay independently readable for viva).

<details>
<summary><strong>🖥️ GUI Walkthrough (Threaded BST)</strong></summary>
<br/>

1. Run `python practical2_gui.py` and choose **Right Single-Threaded BST**  
2. Insert: `50`, `30`, `70`, `20`, `40`  
3. Observe **solid** child edges and **red dashed** right-thread arrows  
4. Click **2. Inorder Traversal** → watch `20 → 30 → 40 → 50 → 70`  
5. Click **3. Display Tree** for CHILD vs THREAD labels  
6. Click **4. Exit** when finished  

**Canvas legend**

| Drawing | Meaning |
| :--- | :--- |
| Teal / filled circle | Tree node (key) |
| Solid grey line | Real left/right **child** |
| Red dashed arrow | Right **thread** → inorder successor |

</details>

---

## 👤 Author & License

| | |
| :--- | :--- |
| **Author Name** | LIAM |
| **GitHub Username** | [`liamdev07`](https://github.com/liamdev07) |
| **GitHub Link** | [https://github.com/liamdev07](https://github.com/liamdev07) |
| **Badge** | [![Author](https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/liamdev07) |

Academic coursework for **03023401PC04** — Practical 2 (CO1). Authored by **LIAM** (`@liamdev07`). Use for learning and viva preparation.

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
</p>
