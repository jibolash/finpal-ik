# tools.py
from typing import Optional
import pandas as pd
from langchain_core.tools import tool
from sample_data import transactions_df, user_profile, CATEGORIES


# ---------- Tools ----------

@tool
def list_transactions(category: Optional[str] = None) -> str:
    """
    Return a formatted table of demo transactions.
    Optionally filter by a high-level category.

    Categories include:
    housing, groceries, dining_out, transport, utilities,
    childcare, fitness, shopping, subscriptions, income, other.
    """
    df = transactions_df.copy()

    if category:
        category = category.lower()
        # 'subscription' is the raw category for multiple subs
        if category == "subscriptions":
            df = df[df["raw_category"].isin(["subscription"])]
        elif category in df["raw_category"].unique():
            df = df[df["raw_category"] == category]
        else:
            # unknown category -> return all instead of error
            pass

    rows = []
    for _, row in df.iterrows():
        rows.append(
            f"{row['date'].date()} | {row['description']} | "
            f"{row['amount']:.2f} | {row['raw_category']}"
        )
    header = "date | description | amount | category"
    return header + "\n" + "\n".join(rows)


@tool
def summarize_spending_by_category() -> str:
    """
    Return total spending per category (excluding income)
    and overall monthly net cash flow.
    """
    df = transactions_df.copy()
    df["month"] = df["date"].dt.to_period("M").astype(str)

    # Spending only (negative amounts)
    spend_df = df[df["amount"] < 0].copy()
    cat_summary = (
        spend_df.groupby("raw_category")["amount"]
        .sum()
        .sort_values()
        .to_dict()
    )

    # Net flow by month (income - expenses)
    net_by_month = df.groupby("month")["amount"].sum().to_dict()

    lines = ["Spending by category (negative = money out):"]
    for cat, total in cat_summary.items():
        lines.append(f"- {cat}: {total:.2f} USD")

    lines.append("\nNet cash flow by month:")
    for month, total in net_by_month.items():
        lines.append(f"- {month}: {total:.2f} USD")

    return "\n".join(lines)


@tool
def get_user_profile() -> str:
    """
    Return a human-readable description of the user's financial profile,
    including goals and risk tolerance.
    """
    profile = user_profile
    lines = [
        f"Name: {profile['name']}",
        f"Age: {profile['age']}",
        f"Household size: {profile['household_size']}",
        f"Monthly income after tax: {profile['monthly_income_after_tax']} USD",
        f"Emergency fund: {profile['emergency_fund_months']} months of expenses",
        f"Risk tolerance: {profile['risk_tolerance']}",
        "Goals:",
    ]
    for g in profile["goals"]:
        lines.append(f"- {g}")

    lines.append("Current investments:")
    for inv in profile["current_investments"]:
        lines.append(
            f"- {inv['type']} at {inv['provider']}: "
            f"{inv['monthly_contribution']} USD/month"
        )

    return "\n".join(lines)


@tool
def get_example_investments() -> str:
    """
    Return a list of example investment options to reason about.
    """
    examples = [
        {
            "name": "Total US Stock Market ETF",
            "ticker": "VTI (example)",
            "risk_level": "high",
            "notes": "Broad US stock exposure, higher volatility, good for long-term growth.",
        },
        {
            "name": "Total Bond Market ETF",
            "ticker": "BND (example)",
            "risk_level": "low",
            "notes": "Broad bond exposure, lower volatility, adds stability.",
        },
        {
            "name": "Global Stock ETF",
            "ticker": "VT (example)",
            "risk_level": "high",
            "notes": "Global diversification across US and international stocks.",
        },
        {
            "name": "High-Yield Savings Account",
            "ticker": "HYSA (example)",
            "risk_level": "very_low",
            "notes": "Cash-like, typically used for emergency funds.",
        },
    ]
    lines = ["Example investment universe (for demo only):"]
    for e in examples:
        lines.append(
            f"- {e['name']} [{e['ticker']}], "
            f"risk: {e['risk_level']}, notes: {e['notes']}"
        )
    return "\n".join(lines)


@tool
def get_transaction_summary() -> str:
    """
    Return a summary of spending by category for the last 3 months,
    including total amounts and percentage of total spending.
    """
    df = transactions_df.copy()
    df["month"] = df["date"].dt.to_period("M").astype(str)

    # Get last 3 months
    recent_months = sorted(df["month"].unique())[-3:]

    # Spending only (negative amounts)
    spend_df = df[(df["amount"] < 0) & (df["month"].isin(recent_months))].copy()

    # Total spending
    total_spending = abs(spend_df["amount"].sum())

    # Spending by category
    cat_summary = (
        spend_df.groupby("raw_category")["amount"]
        .sum()
        .abs()
        .sort_values(ascending=False)
        .to_dict()
    )

    lines = [f"Total spending in last 3 months: ${total_spending:.2f}"]
    lines.append("\nSpending by category:")
    for cat, amount in cat_summary.items():
        percentage = (amount / total_spending) * 100
        lines.append(f"- {cat}: ${amount:.2f} ({percentage:.1f}%)")

    return "\n".join(lines)
