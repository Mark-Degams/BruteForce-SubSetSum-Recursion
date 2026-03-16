# BruteForce Subset Sum Recursion

**Course:** CSC124 (Activity)

This repository contains a Python implementation of the Subset Sum problem solved using brute-force recursion. It is intended as a learning exercise for understanding recursion, combinatorics, and how to explore subsets to find a target sum.

## 📄 Files
- `Implementation.py` — Core recursive solution for the subset sum problem.
- `Visual.py` — Visualization / driver code to run the algorithm and show results.
- `Pseudocode/` — Notes and pseudocode outlining the algorithm and approach.

## ✅ Prerequisites
- **Python 3** (3.8+ recommended)
- **pip** (Python package installer)
- **PyQt5** (required for `Visual.py`)

## ▶️ How to Run
1. Make sure you have the prerequisites installed.
2. Run the visual/demo script:

```bash
pip install pyqt5
python Visual.py
```

3. To run the core implementation directly:

```bash
python Implementation.py
```

(Adjust command if your environment uses `python3`.)

## 🧠 What it does
The code explores all subsets of a given list of numbers and checks if any subset sums to a target value. It demonstrates brute-force recursion and can be used to study how the recursion tree grows.

## 📌 Notes
- This is a school activity for **CSC124**.
- The approach is intentionally brute-force and not optimized for large inputs.

---

## 📜 License
This repository is released under the **MIT License**. See `LICENSE` for details.
