# City Pulse — Project Structure & Execution Guide

This guide explains the repository layout, environment setup, dataset flow, and how to run the **City Pulse** retail analytics pipeline.

For a detailed technical breakdown of `scripts/clean.py` and `scripts/analysis.py`—including every constant, helper function, and pipeline step—see [README.md](README.md).

---

## 1. Repository File Structure

```text
CityPulse-Group1/
├── README.md                  # Explains clean.py and analysis.py
├── PROJECT_GUIDE.md           # Project structure and how to run
├── Group.md                   # Team members
├── capstone_instructions.md   # Project instructions
├── requirements.txt           # Python dependencies
├── setup.sh                   # Setup script
├── data/
│   ├── raw_data.csv           # Raw dataset
│   └── cleaned_data.csv       # Cleaned dataset (generated)
└── scripts/
    ├── clean.py               # Cleans the raw data
    └── analysis.py            # Analyzes the cleaned data
```

### What Each File Does

| Path | Purpose |
| :--- | :--- |
| `README.md` | Explains the `project` , `clean.py` and `analysis.py` (what they do and what each function does). |
| `PROJECT_GUIDE.md` | Shows the folder structure, setup steps, and how to run the project. |
| `Group.md` | Lists the group members and IDs. |
| `capstone_instructions.md` | Original project brief and task list. |
| `requirements.txt` | Lists the required Python libraries (`pandas`, `numpy`). |
| `setup.sh` | Creates `.venv`, activates it, and installs `requirements.txt`. |
| `data/raw_data.csv` | Original raw sales data. |
| `data/cleaned_data.csv` | Cleaned data created by `clean.py` and used by `analysis.py`. |
| `scripts/clean.py` | Cleans `raw_data.csv` and saves `cleaned_data.csv`. |
| `scripts/analysis.py` | Reads `cleaned_data.csv` and prints the business reports. |

---

## 2. Prerequisites

- **Python 3** (tested with `.venv` Python environment)
- Dependencies listed in `requirements.txt`:
  - `pandas>=2.0.0`
  - `numpy>=1.24.0`

---

## 3. How to Run the Project

The pipeline must be executed **in order** from the repository root, because `scripts/analysis.py` depends on `data/cleaned_data.csv` produced by `scripts/clean.py`.


### Step 1 — Clean the Raw Dataset
```bash
python scripts/clean.py
```
**What happens:**
- Reads `data/raw_data.csv`
- Runs all 10 cleaning, standardization, imputation, and feature-engineering steps
- Writes the cleaned dataset to `data/cleaned_data.csv`
- Prints the **City Pulse Cleaning Audit Log** (row counts, dropped records, null verification)

### Step 2 — Run the Business Analysis
```bash
python scripts/analysis.py
```
**What happens:**
- Reads `data/cleaned_data.csv`
- Computes all 10 commercial, operational, and customer analytics metrics
- Prints formatted summary tables to the console

---

