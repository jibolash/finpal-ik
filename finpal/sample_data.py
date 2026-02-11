# sample_data.py
# This file contains all sample/demo data for the FinPal application

from typing import Dict, List, Any
import pandas as pd

# Demo transaction dataset: this mimics a bank export
transactions_data: List[tuple] = [
    ("2025-01-02", "ALDI Groceries",          -86.34, "Checking", "groceries"),
    ("2025-01-03", "Netflix Subscription",    -15.99, "Credit Card", "subscription"),
    ("2025-01-04", "Uber Eats",               -28.50, "Credit Card", "dining_out"),
    ("2025-01-05", "Rent Payment",          -1800.00, "Checking", "housing"),
    ("2025-01-06", "Daycare Center",         -820.00, "Checking", "childcare"),
    ("2025-01-07", "Starbucks",               -6.75, "Credit Card", "coffee"),
    ("2025-01-09", "Shell Gas Station",       -52.10, "Credit Card", "transport"),
    ("2025-01-12", "Gym Membership",          -39.99, "Credit Card", "fitness"),
    ("2025-01-15", "Amazon Purchase",         -64.20, "Credit Card", "shopping"),
    ("2025-01-16", "Paycheck",              +4200.00, "Checking", "income"),
    ("2025-01-20", "Electric Utility",       -145.60, "Checking", "utilities"),
    ("2025-01-22", "Restaurant Dinner",       -94.30, "Credit Card", "dining_out"),
    ("2025-01-25", "Spotify",                 -10.99, "Credit Card", "subscription"),
    ("2025-01-26", "Target Groceries",       -132.80, "Credit Card", "groceries"),
    ("2025-01-28", "Hulu Subscription",        -7.99, "Credit Card", "subscription"),
    ("2025-02-01", "Rent Payment",          -1800.00, "Checking", "housing"),
    ("2025-02-02", "Costco Groceries",       -210.45, "Credit Card", "groceries"),
    ("2025-02-03", "Daycare Center",         -820.00, "Checking", "childcare"),
    ("2025-02-04", "Amazon Purchase",         -43.10, "Credit Card", "shopping"),
    ("2025-02-06", "Paycheck",              +4200.00, "Checking", "income"),
    ("2025-02-09", "Shell Gas Station",       -48.90, "Credit Card", "transport"),
    ("2025-02-14", "Valentine Dinner",      -120.00, "Credit Card", "dining_out"),
    ("2025-02-18", "Electric Utility",       -151.25, "Checking", "utilities"),
    ("2025-02-20", "Gym Membership",         -39.99, "Credit Card", "fitness"),
    ("2025-02-22", "Disney+ Subscription",    -9.99, "Credit Card", "subscription"),
    # Additional sample data
    ("2025-02-25", "Apple Music",             -9.99, "Credit Card", "subscription"),
    ("2025-02-26", "Whole Foods Market",     -156.23, "Credit Card", "groceries"),
    ("2025-02-27", "Mortgage Payment",      -2850.00, "Checking", "housing"),
    ("2025-02-28", "Blue Bottle Coffee",      -5.45, "Credit Card", "dining_out"),
    ("2025-03-01", "Shell Gas Station",       -65.00, "Credit Card", "transport"),
    ("2025-03-02", "Daycare Services Inc",   -1200.00, "Checking", "childcare"),
    ("2025-03-03", "Equinox Gym Membership", -285.00, "Credit Card", "fitness"),
    ("2025-03-04", "Amazon Prime",            -14.99, "Credit Card", "subscription"),
    ("2025-03-05", "Trader Joe's",           -98.76, "Credit Card", "groceries"),
    ("2025-03-06", "Paycheck",              +4500.00, "Checking", "income"),
    ("2025-03-07", "Water Utility",           -45.20, "Checking", "utilities"),
    ("2025-03-08", "Chipotle",               -12.50, "Credit Card", "dining_out"),
    ("2025-03-09", "Uber Ride",              -18.75, "Credit Card", "transport"),
    ("2025-03-10", "Target Shopping",        -67.89, "Credit Card", "shopping"),
    ("2025-03-11", "YouTube Premium",         -13.99, "Credit Card", "subscription"),
    ("2025-03-12", "Safeway Groceries",      -134.56, "Credit Card", "groceries"),
    ("2025-03-13", "Rent Payment",          -1800.00, "Checking", "housing"),
    ("2025-03-14", "Daycare Center",         -820.00, "Checking", "childcare"),
    ("2025-03-15", "Nike Store",             -89.99, "Credit Card", "shopping"),
    ("2025-03-16", "Gas Bill",               -78.45, "Checking", "utilities"),
    ("2025-03-17", "Starbucks Drive-thru",    -4.25, "Credit Card", "dining_out"),
    ("2025-03-18", "Shell Gas Station",       -55.30, "Credit Card", "transport"),
    ("2025-03-19", "Paramount+",              -5.99, "Credit Card", "subscription"),
    ("2025-03-20", "Whole Foods Market",     -145.67, "Credit Card", "groceries"),
    ("2025-03-21", "Paycheck",              +4500.00, "Checking", "income"),
    ("2025-03-22", "LA Fitness",             -49.99, "Credit Card", "fitness"),
    ("2025-03-23", "Best Buy Purchase",      -299.99, "Credit Card", "shopping"),
    ("2025-03-24", "DoorDash",               -32.40, "Credit Card", "dining_out"),
    ("2025-03-25", "Cable TV",               -89.99, "Checking", "utilities"),
    ("2025-03-26", "Uber Eats",              -24.85, "Credit Card", "dining_out"),
    ("2025-03-27", "Costco Membership",      -65.00, "Credit Card", "shopping"),
    ("2025-03-28", "Shell Gas Station",       -42.15, "Credit Card", "transport"),
    ("2025-03-29", "Apple TV+",               -6.99, "Credit Card", "subscription"),
    ("2025-03-30", "Kroger Groceries",       -112.34, "Credit Card", "groceries"),
    ("2025-03-31", "Mortgage Payment",      -2850.00, "Checking", "housing"),
]

# Create pandas DataFrame from transaction data
transactions_df = pd.DataFrame(
    transactions_data,
    columns=["date", "description", "amount", "account", "raw_category"],
)
transactions_df["date"] = pd.to_datetime(transactions_df["date"])

# User profile data
user_profile: Dict[str, Any] = {
    "name": "Alex Doe",
    "age": 34,
    "household_size": 4,
    "monthly_income_after_tax": 4200,
    "emergency_fund_months": 1.5,  # months of expenses saved
    "risk_tolerance": "moderate",  # low / moderate / high
    "goals": [
        "Build a 6-month emergency fund",
        "Invest regularly for retirement",
        "Reduce dining out spend by 25%",
    ],
    "current_investments": [
        {"type": "401k", "provider": "Employer 401k", "monthly_contribution": 400},
        {"type": "brokerage", "provider": "Vanguard", "monthly_contribution": 150},
    ],
}

# Transaction categories
CATEGORIES: List[str] = [
    "housing",
    "groceries",
    "dining_out",
    "transport",
    "utilities",
    "childcare",
    "fitness",
    "shopping",
    "subscriptions",
    "income",
    "other",
]

# User accounts data
user_accounts: List[Dict[str, Any]] = [
    # Checking Accounts
    {
        "id": "1",
        "name": "Premium Checking",
        "type": "checking",
        "balance": 12450.75,
        "institution": "Chase",
        "lastSync": "2024-05-20",
    },
    {
        "id": "2",
        "name": "Everyday Checking",
        "type": "checking",
        "balance": 8750.25,
        "institution": "Bank of America",
        "lastSync": "2024-05-20",
    },
    # Investment & Retirement Accounts
    {
        "id": "3",
        "name": "Brokerage Account",
        "type": "investment",
        "balance": 89000.5,
        "institution": "Vanguard",
        "lastSync": "2024-05-20",
    },
    {
        "id": "4",
        "name": "Traditional 401k",
        "type": "retirement",
        "balance": 156340.22,
        "institution": "Fidelity",
        "lastSync": "2024-05-19",
    },
    # Credit Cards (negative balance = amount owed, creditLimit = total available)
    {
        "id": "5",
        "name": "Sapphire Preferred",
        "type": "credit_card",
        "balance": -2450.15,  # Amount owed
        "creditLimit": 25000,  # Total credit limit
        "institution": "Chase",
        "lastSync": "2024-05-20",
    },
    {
        "id": "6",
        "name": "Freedom Unlimited",
        "type": "credit_card",
        "balance": -1250.75,
        "creditLimit": 12000,
        "institution": "Chase",
        "lastSync": "2024-05-20",
    },
    {
        "id": "7",
        "name": "Cash Back Card",
        "type": "credit_card",
        "balance": -3200.50,
        "creditLimit": 15000,
        "institution": "Capital One",
        "lastSync": "2024-05-20",
    },
    {
        "id": "8",
        "name": "Travel Rewards",
        "type": "credit_card",
        "balance": -1850.25,
        "creditLimit": 20000,
        "institution": "American Express",
        "lastSync": "2024-05-20",
    },
    # Loans (positive balance = amount owed)
    {
        "id": "9",
        "name": "Primary Mortgage",
        "type": "mortgage",
        "balance": 285000.00,  # Amount owed
        "institution": "Wells Fargo",
        "lastSync": "2024-05-19",
    },
    {
        "id": "10",
        "name": "Car Loan",
        "type": "car_loan",
        "balance": 18500.00,
        "institution": "Toyota Financial",
        "lastSync": "2024-05-19",
    },
    {
        "id": "11",
        "name": "Personal Loan",
        "type": "personal_loan",
        "balance": 7500.00,
        "institution": "SoFi",
        "lastSync": "2024-05-19",
    },
]