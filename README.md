# BruteForce Subset Sum Recursion (DFS Visualizer)

**Course:** CSC124 (Activity)

This repository contains a Python implementation of the **Subset Sum** problem using brute-force recursion, accompanied by an interactive **DFS traversal visualizer** built with **PyQt5**.

The goal is to help you understand recursion, how the recursion tree grows, and how the algorithm explores subsets to find a target sum.

---
**Sample App**

![alt text](Visual.png)
---
## 📁 Project Structure

```
BruteForceSubsetRecursion/
├── main.py            # Entry point — run this to launch the visualizer
├── main_window.py     # Main application window (DFSVisualizer)
├── widgets.py         # Reusable widgets: ZoomableView, NodeItem, CodePanel
├── algorithm.py       # DFS logic + tree layout (Reingold-Tilford)
├── theme.py           # Colors, fonts, layout constants, shared styles
├── code_content.py    # Pseudocode + implementations (Python, C, C++, Java)
├── LICENSE            # MIT License
└── README.md          # This file
```

---

## ✅ Prerequisites

- **Python 3.8+**
- **pip** (Python package installer)
- **PyQt5** (required for the visualizer)

Install PyQt5:

```bash
pip install PyQt5
```

---

## ▶️ How to Run

### Launch the visualizer

```bash
python main.py
```
---

## 🧠 What it does

The app explores all subsets of a given list of numbers and checks if any subset sums to a target value. The visualizer shows the recursion tree and highlights which branches lead to a valid subset and which do not.

---

## ✨ Features

- **Interactive recursion tree** — step through DFS traversal one node at a time
- **Node colors**
  - 🔵 Blue — currently visiting
  - 🟢 Green — found a valid subset
  - 🔴 Red — dead end (sum doesn't match)
  - Gray — already processed
- **Editable input** — change `nums` and `target` inside the app, then press Enter or Apply
- **Playback controls** — Prev, Next, Play/Pause, Reset, and speed slider
- **Zoom & Pan**
  - Mouse scroll wheel → zoom in/out
  - Trackpad swipe → pan (up/down/left/right)
  - Ctrl + scroll → zoom
  - Click & drag → pan
  - Buttons: ＋ Zoom In, － Zoom Out, ⊡ Fit All
- **Code Viewer panel**
  - Pseudocode
  - Implementation examples (Python, C, C++, Java)

---

## 📌 Notes

- This is a school activity for **CSC124**.
- The approach is intentionally brute-force and is not optimized for large inputs.

---

## 📜 License

This repository is released under the **MIT License**. See `LICENSE` for details.
