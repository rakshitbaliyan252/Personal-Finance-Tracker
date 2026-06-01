# 💰 Personal Finance Tracker

A command-line personal finance tracker built with **Python**, **pandas**, and **matplotlib**.
Track your income and expenses, generate visual dashboards, and analyze your spending habits — all from your terminal.

---

## 📁 Project Structure

```
finance_tracker/
├── finance_tracker.py   # Main app with interactive CLI menu
├── analyze.py           # One-click full report + dashboard generator
├── transactions.csv     # Your data (auto-created on first use)
├── requirements.txt     # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the interactive tracker
```bash
python finance_tracker.py
```

### 3. Or generate the full dashboard instantly
```bash
python analyze.py
```

---

## 🕹️ Features

### `finance_tracker.py` — Interactive Menu
| Option | Description |
|---|---|
| 1. Add Income | Log salary, freelance, or other income |
| 2. Add Expense | Log food, rent, transport, shopping etc. |
| 3. View Summary | Total income, expenses, balance + top categories |
| 4. Monthly Breakdown | Month-by-month income vs expenses table |
| 5. Generate All Charts | Save all 4 charts as PNG files |
| 6. View All Transactions | Print full transaction history |

### `analyze.py` — Instant Dashboard
- Prints a full financial report in the terminal
- Generates a **4-panel dashboard** saved as `finance_dashboard.png`:
  - Metric cards (Income / Expenses / Balance)
  - Income vs Expenses bar chart
  - Spending by Category donut chart
  - Monthly trend line chart

---

## 📊 Charts Generated

| File | Description |
|---|---|
| `chart_income_vs_expense.png` | Bar chart comparing totals |
| `chart_spending_by_category.png` | Donut chart by category |
| `chart_monthly_trend.png` | Line chart over months |
| `chart_daily_expenses.png` | Daily expenses for latest month |
| `finance_dashboard.png` | Combined 4-panel dashboard |

---

## 🗂️ Transaction Categories

**Income:** Salary, Freelance, Other

**Expenses:** Food, Transport, Rent, Shopping, Entertainment, Health, Education, Other

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.x | Core language |
| pandas | Data loading, filtering, grouping |
| matplotlib | All charts and visualizations |
| CSV | Lightweight data storage |

---

## 📸 Sample Output

```
==========================================
       FINANCIAL SUMMARY
==========================================
  Total Income   : ₹74,000.00
  Total Expenses : ₹52,353.00
  Net Balance    : ₹21,647.00
==========================================

  Top Spending Categories:
    Rent               ₹24,000.00
    Food               ₹10,955.00
    Shopping            ₹6,500.00
    Entertainment       ₹3,500.00
    Education           ₹3,297.00
```

---

## 🎯 Why This Project

This project demonstrates core **Data Analytics** skills:
- Data ingestion and cleaning with **pandas**
- Aggregation and grouping (`groupby`, `sum`, `unstack`)
- Time-series analysis (monthly trends)
- Data visualization with **matplotlib**
- Real-world financial domain knowledge

Perfect for showcasing on a resume or LinkedIn as a beginner DA portfolio project.

---

## 📄 License

MIT License — free to use and modify.
