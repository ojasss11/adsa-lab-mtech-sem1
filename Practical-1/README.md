# Practical 1 — Stacks & Queues

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img alt="GUI" src="https://img.shields.io/badge/GUI-Tkinter-2E86C1?style=for-the-badge"/>
  <img alt="Status" src="https://img.shields.io/badge/Status-Implemented-0E8A16?style=for-the-badge"/>
  <img alt="Course" src="https://img.shields.io/badge/03023401PC04-Lab-6C3483?style=for-the-badge"/>
</p>

<p align="center">
  <strong>LIFO &amp; FIFO foundations</strong> — array and linked-list stacks &amp; queues with CLI + Tkinter visualizers.<br/>
  Course <code>03023401PC04</code> · Author <a href="https://github.com/liamdev07">LIAM · @liamdev07</a>
</p>

---

## 📌 Overview

Practical 1 establishes the linear ADTs that underpin every later laboratory module: **Stack (LIFO)** and **Queue (FIFO)**, realized with both **static arrays** and **dynamic linked lists**, including circular wrap-around for the array queue. Students run **one** Tkinter launcher; the four ADT modules stay separate under `implementations/` for viva.

<details>
<summary><strong>🎯 Learning Objectives</strong></summary>
<br/>

1. Understand LIFO (Stack) and FIFO (Queue) as Abstract Data Types  
2. Implement `push` / `pop` / `peek` for array-based and linked-list stacks  
3. Implement `enqueue` / `dequeue` / `peek` for circular-array and linked-list queues  
4. Compare time/space trade-offs (array vs linked list)  
5. Handle overflow and underflow correctly  

</details>

<details>
<summary><strong>📐 Complexity Snapshot</strong></summary>
<br/>

| Structure | Push / Enqueue | Pop / Dequeue | Peek | Extra Space |
| :--- | :---: | :---: | :---: | :---: |
| Array Stack | O(1) | O(1) | O(1) | O(n) fixed |
| Linked-List Stack | O(1) | O(1) | O(1) | O(n) dynamic |
| Circular Array Queue | O(1) | O(1) | O(1) | O(n) fixed |
| Linked-List Queue | O(1)* | O(1)* | O(1) | O(n) dynamic |

\* With front/rear pointers.

</details>

---

## 📦 File Manifest

| Script | Data Structure | Interface | Core Operations | Link |
| :--- | :--- | :---: | :--- | :--- |
| `practical1_gui.py` | **Launcher (run this)** | **Tkinter GUI** | Pick Array Stack · Linked-List Stack · Circular Array Queue · Linked-List Queue | [`practical1_gui.py`](practical1_gui.py) |
| `implementations/stack_using_array.py` | Fixed-capacity **Array Stack** | Library + CLI | `push` · `pop` · `peek` · overflow / underflow | [`implementations/stack_using_array.py`](implementations/stack_using_array.py) |
| `implementations/stack_using_linkedlist.py` | Singly **Linked-List Stack** | Library + CLI | `push` · `pop` · `peek` · menu-driven demo | [`implementations/stack_using_linkedlist.py`](implementations/stack_using_linkedlist.py) |
| `implementations/circular_array_queue.py` | **Circular Array Queue** | Library + CLI | `enqueue` · `dequeue` · `peek` · modulo wrap-around | [`implementations/circular_array_queue.py`](implementations/circular_array_queue.py) |
| `implementations/linkedlist_queue.py` | **Linked-List Queue** | Library + CLI | `enqueue` · `dequeue` · `peek` · front / rear pointers | [`implementations/linkedlist_queue.py`](implementations/linkedlist_queue.py) |
| `lab-objectives.md` | Docs | — | Original lab objectives checklist | [`lab-objectives.md`](lab-objectives.md) |
| `README.md` | Docs | — | This document | [`README.md`](README.md) |

```text
Practical-1/
├── practical1_gui.py          # ← the only file students run
├── implementations/
│   ├── stack_using_array.py
│   ├── stack_using_linkedlist.py
│   ├── circular_array_queue.py
│   └── linkedlist_queue.py
├── lab-objectives.md
└── README.md
```

---

## 🚀 Setup & Run

**Prerequisites:** Python **3.x** · **Tkinter** (standard CPython) · no extra packages

> **Students should run only** `python practical1_gui.py`

```bash
# From repository root
cd Practical-1

python practical1_gui.py
```

The launcher titled **Practical 1 – Stacks & Queues** lists four options. After you select one, a child window opens the interactive demo for that module (buttons + visualization + the original implementation console). Close the child window to pick another ADT. The four implementations are **not** merged into one class — the GUI imports them from `implementations/`.

<details>
<summary><strong>🖥️ Expected UX Notes</strong></summary>
<br/>

| Choice in the launcher | What you should see |
| :--- | :--- |
| Array Stack | Capacity dialog, then push / pop / peek with overflow / underflow |
| Linked-List Stack | Dynamic stack; Top = head of the list |
| Circular Array Queue | Capacity dialog; Front / Rear wrap with modulo |
| Linked-List Queue | Dynamic FIFO with front and rear pointers |

Optional (viva / teaching only): each file under `implementations/` still has a CLI `main()` if you run it directly.

</details>

---

## 👤 Author & License

| | |
| :--- | :--- |
| **Author Name** | LIAM |
| **GitHub Username** | [`liamdev07`](https://github.com/liamdev07) |
| **GitHub Link** | [https://github.com/liamdev07](https://github.com/liamdev07) |
| **Badge** | [![Author](https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/liamdev07) |

Academic coursework for **03023401PC04** — Practical 1. Authored by **LIAM** (`@liamdev07`). Use for learning and viva preparation.

<p align="center">
  <a href="https://github.com/liamdev07">
    <img alt="Author" src="https://img.shields.io/badge/Author-LIAM--liamdev07-181717?style=for-the-badge&logo=github&logoColor=white"/>
  </a>
</p>
