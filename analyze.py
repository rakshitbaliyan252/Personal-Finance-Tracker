"""
analyze.py — Run this to instantly generate all charts and a full report
from your transactions.csv without using the menu.

Usage:
    python analyze.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec

CSV_FILE = "transactions.csv"

COLORS = {
    "Salary":        "#378ADD",
    "Freelance":     "#1D9E75",
    "Food":          "#E24B4A",
    "Transport":     "#EF9F27",
    "Rent":          "#7F77DD",
    "Shopping":      "#D4537E",
    "Entertainment": "#D85A30",
    "Health":        "#639922",
    "Education":     "#5DCAA5",
    "Other":         "#888780",
    "Income":        "#1D9E75",
    "Expenses":      "#E24B4A",
}

# ── Load ──────────────────────────────────────
df = pd.read_csv(CSV_FILE, parse_dates=["date"])
df["month"] = df["date"].dt.to_period("M")

income_total  = df[df["type"] == "income"]["amount"].sum()
expense_total = df[df["type"] == "expense"]["amount"].sum()
balance       = income_total - expense_total
savings_rate  = (balance / income_total * 100) if income_total > 0 else 0

# ── Console Report ─────────────────────────────
print("\n" + "="*50)
print("        PERSONAL FINANCE REPORT")
print("="*50)
print(f"  Total Income    : ₹{income_total:>10,.2f}")
print(f"  Total Expenses  : ₹{expense_total:>10,.2f}")
print(f"  Net Balance     : ₹{balance:>10,.2f}")
print(f"  Savings Rate    :  {savings_rate:>9.1f}%")
print("="*50)

expenses_df = df[df["type"] == "expense"]
cat_totals  = expenses_df.groupby("category")["amount"].sum().sort_values(ascending=False)

print("\n  Spending Breakdown:")
for cat, amt in cat_totals.items():
    pct = amt / expense_total * 100
    bar = "█" * int(pct / 2)
    print(f"  {cat:<16} ₹{amt:>7,.0f}  {pct:>5.1f}%  {bar}")

monthly = (
    df.groupby(["month", "type"])["amount"]
    .sum().unstack(fill_value=0)
)
monthly["balance"] = monthly.get("income", 0) - monthly.get("expense", 0)

print("\n  Monthly Summary:")
print(f"  {'Month':<10} {'Income':>10} {'Expenses':>10} {'Balance':>10}")
print("  " + "-"*44)
for period, row in monthly.iterrows():
    sign = "+" if row.get("balance", 0) >= 0 else ""
    print(f"  {str(period):<10} ₹{row.get('income',0):>8,.0f} ₹{row.get('expense',0):>8,.0f} {sign}₹{row.get('balance',0):>7,.0f}")
print()

# ── Dashboard Figure ───────────────────────────
fig = plt.figure(figsize=(14, 10))
fig.patch.set_facecolor("white")
fig.suptitle("Personal Finance Dashboard", fontsize=18, fontweight="bold", y=0.98)

gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.35)

# -- Metric boxes (top row) --
metrics = [
    ("Total Income",   f"₹{income_total:,.0f}",  "#E1F5EE", "#0F6E56"),
    ("Total Expenses", f"₹{expense_total:,.0f}", "#FCEBEB", "#A32D2D"),
    ("Net Balance",    f"₹{balance:,.0f}",        "#E6F1FB", "#185FA5"),
]
for i, (label, value, bg, fg) in enumerate(metrics):
    ax = fig.add_subplot(gs[0, i])
    ax.set_facecolor(bg)
    ax.text(0.5, 0.62, value, ha="center", va="center", transform=ax.transAxes,
            fontsize=20, fontweight="bold", color=fg)
    ax.text(0.5, 0.25, label, ha="center", va="center", transform=ax.transAxes,
            fontsize=11, color=fg, alpha=0.8)
    for sp in ax.spines.values():
        sp.set_edgecolor(fg); sp.set_alpha(0.3)
    ax.set_xticks([]); ax.set_yticks([])

# -- Bar chart: Income vs Expenses --
ax1 = fig.add_subplot(gs[1, 0])
bars = ax1.bar(["Income", "Expenses"], [income_total, expense_total],
               color=[COLORS["Income"], COLORS["Expenses"]],
               width=0.5, edgecolor="white", linewidth=1.5)
for bar, val in zip(bars, [income_total, expense_total]):
    ax1.text(bar.get_x() + bar.get_width()/2,
             bar.get_height() + max(income_total, expense_total)*0.02,
             f"₹{val:,.0f}", ha="center", fontsize=9, fontweight="bold")
ax1.set_title("Income vs Expenses", fontsize=11, fontweight="bold")
ax1.set_facecolor("#f9f9f9")
ax1.spines[["top","right"]].set_visible(False)
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f"₹{x/1000:.0f}k"))
ax1.grid(axis="y", linestyle="--", alpha=0.4)

# -- Donut chart: Spending by category --
ax2 = fig.add_subplot(gs[1, 1:])
pie_colors = [COLORS.get(c, "#888780") for c in cat_totals.index]
wedges, _, autotexts = ax2.pie(
    cat_totals.values, colors=pie_colors, autopct="%1.1f%%",
    startangle=140, wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2),
    pctdistance=0.75
)
for at in autotexts:
    at.set_fontsize(8); at.set_color("white"); at.set_fontweight("bold")
ax2.text(0, 0, f"₹{expense_total:,.0f}\nSpent", ha="center", va="center",
         fontsize=10, fontweight="bold", color="#333")
legend_patches = [mpatches.Patch(color=pie_colors[i], label=f"{c}  ₹{cat_totals[c]:,.0f}")
                  for i, c in enumerate(cat_totals.index)]
ax2.legend(handles=legend_patches, loc="center left", bbox_to_anchor=(1.02, 0.5),
           fontsize=8, frameon=False)
ax2.set_title("Spending by Category", fontsize=11, fontweight="bold")

# -- Line chart: Monthly trend --
ax3 = fig.add_subplot(gs[2, :])
month_labels = [str(m) for m in monthly.index]
if "income" in monthly.columns:
    ax3.plot(month_labels, monthly["income"], marker="o", linewidth=2.5,
             color=COLORS["Income"], label="Income", markersize=6)
    ax3.fill_between(month_labels, monthly["income"], alpha=0.08, color=COLORS["Income"])
if "expense" in monthly.columns:
    ax3.plot(month_labels, monthly["expense"], marker="s", linewidth=2.5,
             color=COLORS["Expenses"], label="Expenses", markersize=6, linestyle="--")
    ax3.fill_between(month_labels, monthly["expense"], alpha=0.08, color=COLORS["Expenses"])
ax3.set_title("Monthly Income vs Expenses Trend", fontsize=11, fontweight="bold")
ax3.set_facecolor("#f9f9f9")
ax3.spines[["top","right"]].set_visible(False)
ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f"₹{x:,.0f}"))
ax3.grid(linestyle="--", alpha=0.4)
ax3.legend(fontsize=10)
plt.xticks(rotation=20, ha="right")

plt.savefig("finance_dashboard.png", dpi=150, bbox_inches="tight")
print("  Dashboard saved: finance_dashboard.png\n")
plt.show()
