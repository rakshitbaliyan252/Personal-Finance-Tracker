import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os
from datetime import datetime

CSV_FILE = "transactions.csv"

# ─────────────────────────────────────────────
# 1. DATA MANAGEMENT
# ─────────────────────────────────────────────

def load_data():
    """Load transactions from CSV. Returns empty DataFrame if file not found."""
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE, parse_dates=["date"])
        return df
    else:
        return pd.DataFrame(columns=["date", "type", "category", "amount", "note"])


def save_data(df):
    """Save transactions to CSV."""
    df.to_csv(CSV_FILE, index=False)
    print(f"  Data saved to {CSV_FILE}")


def add_transaction(df, txn_type, category, amount, date, note=""):
    """Add a new income or expense transaction."""
    new_row = {
        "date": pd.to_datetime(date),
        "type": txn_type.lower(),
        "category": category,
        "amount": float(amount),
        "note": note
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    return df


# ─────────────────────────────────────────────
# 2. SUMMARY / ANALYSIS
# ─────────────────────────────────────────────

def print_summary(df):
    """Print key financial metrics to the console."""
    if df.empty:
        print("No transactions found.")
        return

    income  = df[df["type"] == "income"]["amount"].sum()
    expense = df[df["type"] == "expense"]["amount"].sum()
    balance = income - expense

    print("\n" + "="*40)
    print("       FINANCIAL SUMMARY")
    print("="*40)
    print(f"  Total Income   : ₹{income:,.2f}")
    print(f"  Total Expenses : ₹{expense:,.2f}")
    print(f"  Net Balance    : ₹{balance:,.2f}")
    print("="*40)

    # Top spending categories
    expenses = df[df["type"] == "expense"]
    if not expenses.empty:
        print("\n  Top Spending Categories:")
        cat_summary = (
            expenses.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )
        for cat, amt in cat_summary.items():
            print(f"    {cat:<18} ₹{amt:,.2f}")
    print()


def monthly_summary(df):
    """Print month-by-month income vs expense breakdown."""
    if df.empty:
        print("No transactions found.")
        return

    df["month"] = df["date"].dt.to_period("M")
    monthly = (
        df.groupby(["month", "type"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .rename(columns={"income": "Income", "expense": "Expenses"})
    )
    monthly["Balance"] = monthly.get("Income", 0) - monthly.get("Expenses", 0)

    print("\n" + "="*55)
    print("           MONTHLY BREAKDOWN")
    print("="*55)
    print(f"  {'Month':<12} {'Income':>12} {'Expenses':>12} {'Balance':>12}")
    print("-"*55)
    for period, row in monthly.iterrows():
        inc = row.get("Income", 0)
        exp = row.get("Expenses", 0)
        bal = row.get("Balance", 0)
        sign = "+" if bal >= 0 else ""
        print(f"  {str(period):<12} ₹{inc:>10,.0f} ₹{exp:>10,.0f} {sign}₹{bal:>9,.0f}")
    print("="*55 + "\n")


# ─────────────────────────────────────────────
# 3. VISUALIZATIONS
# ─────────────────────────────────────────────

COLORS = {
    "Income":        "#1D9E75",
    "Expenses":      "#E24B4A",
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
}


def plot_income_vs_expense(df):
    """Bar chart: total income vs total expenses."""
    income  = df[df["type"] == "income"]["amount"].sum()
    expense = df[df["type"] == "expense"]["amount"].sum()

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(["Income", "Expenses"], [income, expense],
                  color=[COLORS["Income"], COLORS["Expenses"]],
                  width=0.4, edgecolor="white", linewidth=1.5)

    for bar, val in zip(bars, [income, expense]):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(income, expense) * 0.02,
                f"₹{val:,.0f}", ha="center", va="bottom", fontsize=11, fontweight="bold")

    ax.set_title("Income vs Expenses", fontsize=14, fontweight="bold", pad=15)
    ax.set_ylabel("Amount (₹)", fontsize=11)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    ax.set_facecolor("#f9f9f9")
    fig.patch.set_facecolor("white")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_income_vs_expense.png", dpi=150, bbox_inches="tight")
    print("  Saved: chart_income_vs_expense.png")
    plt.show()


def plot_spending_by_category(df):
    """Donut chart: expenses broken down by category."""
    expenses = df[df["type"] == "expense"]
    if expenses.empty:
        print("  No expense data to plot.")
        return

    cat_data = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
    colors   = [COLORS.get(c, "#888780") for c in cat_data.index]

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        cat_data.values,
        labels=None,
        colors=colors,
        autopct="%1.1f%%",
        startangle=140,
        wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2),
        pctdistance=0.75
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_color("white")
        at.set_fontweight("bold")

    # Centre label
    total = cat_data.sum()
    ax.text(0, 0, f"₹{total:,.0f}\nTotal", ha="center", va="center",
            fontsize=11, fontweight="bold", color="#333")

    # Legend
    legend_patches = [
        mpatches.Patch(color=colors[i], label=f"{cat}  ₹{cat_data[cat]:,.0f}")
        for i, cat in enumerate(cat_data.index)
    ]
    ax.legend(handles=legend_patches, loc="lower center",
              bbox_to_anchor=(0.5, -0.18), ncol=3, fontsize=9, frameon=False)

    ax.set_title("Spending by Category", fontsize=14, fontweight="bold", pad=15)
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    plt.savefig("chart_spending_by_category.png", dpi=150, bbox_inches="tight")
    print("  Saved: chart_spending_by_category.png")
    plt.show()


def plot_monthly_trend(df):
    """Line chart: monthly income and expenses over time."""
    df["month"] = df["date"].dt.to_period("M")
    monthly = (
        df.groupby(["month", "type"])["amount"]
        .sum()
        .unstack(fill_value=0)
    )
    months = [str(m) for m in monthly.index]

    fig, ax = plt.subplots(figsize=(8, 4))

    if "income" in monthly.columns:
        ax.plot(months, monthly["income"], marker="o", linewidth=2.5,
                color=COLORS["Income"], label="Income", markersize=6)
        ax.fill_between(months, monthly["income"], alpha=0.08, color=COLORS["Income"])

    if "expense" in monthly.columns:
        ax.plot(months, monthly["expense"], marker="s", linewidth=2.5,
                color=COLORS["Expenses"], label="Expenses", markersize=6, linestyle="--")
        ax.fill_between(months, monthly["expense"], alpha=0.08, color=COLORS["Expenses"])

    ax.set_title("Monthly Income vs Expenses Trend", fontsize=14, fontweight="bold", pad=15)
    ax.set_ylabel("Amount (₹)", fontsize=11)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    ax.set_facecolor("#f9f9f9")
    fig.patch.set_facecolor("white")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(linestyle="--", alpha=0.4)
    ax.legend(fontsize=11)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("chart_monthly_trend.png", dpi=150, bbox_inches="tight")
    print("  Saved: chart_monthly_trend.png")
    plt.show()


def plot_daily_expenses(df):
    """Bar chart: daily expense totals for the current month."""
    expenses = df[df["type"] == "expense"].copy()
    if expenses.empty:
        print("  No expense data to plot.")
        return

    latest_month = expenses["date"].dt.to_period("M").max()
    monthly_exp  = expenses[expenses["date"].dt.to_period("M") == latest_month]
    daily        = monthly_exp.groupby(monthly_exp["date"].dt.day)["amount"].sum()

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(daily.index, daily.values, color=COLORS["Expenses"], edgecolor="white", linewidth=0.5)
    ax.set_title(f"Daily Expenses — {latest_month}", fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Day of Month", fontsize=11)
    ax.set_ylabel("Amount (₹)", fontsize=11)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    ax.set_facecolor("#f9f9f9")
    fig.patch.set_facecolor("white")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("chart_daily_expenses.png", dpi=150, bbox_inches="tight")
    print("  Saved: chart_daily_expenses.png")
    plt.show()


def generate_all_charts(df):
    """Generate and save all 4 charts."""
    print("\n  Generating charts...")
    plot_income_vs_expense(df)
    plot_spending_by_category(df)
    plot_monthly_trend(df)
    plot_daily_expenses(df)
    print("  All charts saved!\n")


# ─────────────────────────────────────────────
# 4. CLI MENU
# ─────────────────────────────────────────────

def menu():
    df = load_data()
    print("\n╔══════════════════════════════════╗")
    print("║   Personal Finance Tracker 💰    ║")
    print("╚══════════════════════════════════╝")

    while True:
        print("\n  1. Add Income")
        print("  2. Add Expense")
        print("  3. View Summary")
        print("  4. Monthly Breakdown")
        print("  5. Generate All Charts")
        print("  6. View All Transactions")
        print("  7. Exit")
        choice = input("\n  Enter choice (1-7): ").strip()

        if choice == "1":
            print("\n  Categories: Salary, Freelance, Other")
            cat    = input("  Category   : ").strip() or "Other"
            amount = input("  Amount (₹) : ").strip()
            date   = input("  Date (YYYY-MM-DD) [today]: ").strip() or datetime.today().strftime("%Y-%m-%d")
            note   = input("  Note (optional): ").strip()
            df = add_transaction(df, "income", cat, amount, date, note)
            save_data(df)
            print("  ✓ Income added!")

        elif choice == "2":
            print("\n  Categories: Food, Transport, Rent, Shopping, Entertainment, Health, Education, Other")
            cat    = input("  Category   : ").strip() or "Other"
            amount = input("  Amount (₹) : ").strip()
            date   = input("  Date (YYYY-MM-DD) [today]: ").strip() or datetime.today().strftime("%Y-%m-%d")
            note   = input("  Note (optional): ").strip()
            df = add_transaction(df, "expense", cat, amount, date, note)
            save_data(df)
            print("  ✓ Expense added!")

        elif choice == "3":
            print_summary(df)

        elif choice == "4":
            monthly_summary(df)

        elif choice == "5":
            generate_all_charts(df)

        elif choice == "6":
            if df.empty:
                print("  No transactions yet.")
            else:
                print("\n" + df.sort_values("date", ascending=False).to_string(index=False))

        elif choice == "7":
            print("\n  Goodbye! Keep tracking 💪\n")
            break

        else:
            print("  Invalid choice. Try again.")


if __name__ == "__main__":
    menu()
