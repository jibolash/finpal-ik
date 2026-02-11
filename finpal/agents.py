# agents.py
import os
from datetime import datetime
from typing import Literal
import json
import importlib

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

# Optional dependency: if finnhub isn't installed, we fall back to mock market data.
try:
    finnhub = importlib.import_module("finnhub")
except ModuleNotFoundError:
    finnhub = None

from tools import (
    list_transactions,
    summarize_spending_by_category,
    get_user_profile,
    get_example_investments,
    get_transaction_summary,
)


def _answer_with_demo_data(query: str) -> str:
    print("Answering query with general qa")
    """Fallback: answer arbitrary questions using the full demo dataset as context."""
    from sample_data import transactions_df, user_profile, user_accounts, CATEGORIES

    df = transactions_df.copy()
    # Ensure JSON-serializable values
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    transactions = df.to_dict(orient="records")

    demo_context = {
        "user_profile": user_profile,
        "accounts": user_accounts,
        "categories": CATEGORIES,
        "transactions": transactions,
    }

    prompt = f"""
You are FinPal, a helpful personal finance assistant.

The user asked an arbitrary question that is not handled by any specialized tool-based agent.
Use ONLY the demo data provided below to answer the user's question as best as possible.
If the question cannot be answered from the demo data, say what information is missing and what you would need.

User query: {query}

Demo data (JSON):
{json.dumps(demo_context, ensure_ascii=False)}
""".strip()

    model = get_base_model()
    response = model.invoke([{"role": "user", "content": prompt}])
    return response.content.strip()

# ---------- Base LLM ----------

def get_base_model():
    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2,
    )

# ---------- Transaction Classifier Agent ----------

transaction_classifier_prompt = """
You are a Transaction Classification Agent.

You are given a table of financial transactions for a single user.
Your job:
1. Classify each transaction into high-level categories, such as:
   housing, groceries, dining_out, transport, utilities, childcare,
   fitness, shopping, subscriptions, income, other.
2. Identify any transactions that might be miscategorized.
3. Summarize key patterns (e.g., how many dining_out transactions, unusual spikes, etc).

Use the `list_transactions` tool to view the raw transactions.
Return a concise explanation plus an easy-to-read summary of categories and any observations.
Return the response as a valid JSON object in the following format:
{
    "transactionCategories": "["category name: total amount spent on category", "category name: total amount spent on category"]",
    "observations": "["observation 1", "observation 2", ...]",
    "optimizationSuggestions": "["suggestion 1", "suggestion 2", ...]"
}
"""

transaction_classifier_agent = create_react_agent(
    model=get_base_model(),
    tools=[list_transactions],
    prompt=transaction_classifier_prompt.strip(),
)


# ---------- Expense Analysis Agent ----------

expense_analysis_prompt = """
You are an Expense Analysis Agent.

You analyze the user's spending patterns over the past few months.
Your job:
1. Use tools to inspect spending by category and by month.
2. Identify 3–5 key insights about where money is going.
3. Suggest 2–3 specific, actionable recommendations to optimize spending
   (e.g., reduce certain categories, set limits, or reallocate to savings).

Use the `summarize_spending_by_category` tool to understand overall spending.
Optionally, you can also call `list_transactions` for deeper inspection by category.
Keep the tone practical and non-judgmental.

IMPORTANT: Return ONLY a valid JSON object with no additional text, explanations, or formatting. The response must be parseable by json.loads().

Return the response as a valid JSON object in the following format:
{
    "transactionCategories": [
        "groceries: $120,
        "subscriptions: $100",
        "dining_out: $250"
    ],
    "observations": [
        "Total dining_out transactions: 8, with a significant expense on Valentine's Dinner (-120.00).",
        "Groceries are a major expense category, with multiple purchases each month.",
        "Childcare costs are consistently high, with payments of -820.00 each month."
    ],
    "optimizationSuggestions": [
        "Consider reducing the number of subscription services to save money.",
        "Evaluate dining_out expenses and try to limit them to once a week or opt for cheaper alternatives.",
        "Look for discounts or bulk buying options for groceries to reduce overall spending."
    ]
}
"""

expense_analysis_agent = create_react_agent(
    model=get_base_model(),
    tools=[summarize_spending_by_category, list_transactions],
    prompt=expense_analysis_prompt.strip(),
)


# ---------- Investment Advisor Agent ----------

investment_advisor_prompt = """
You are an Investment Advisor Agent.

Your job:
1. Review the user's profile (income, risk tolerance, goals, existing investments).
2. Optionally look at their spending to understand capacity to invest more.
3. Suggest a general investment strategy that matches their risk tolerance and goals.
4. Suggest how they might prioritize:
   - building an emergency fund vs
   - investing in stock/bond ETFs vs
   - paying down debt (if applicable; if no info, just note assumptions).

You have the following tools:
- `get_user_profile`: to see the user's situation and goals.
- `summarize_spending_by_category`: to understand cash flow.
- `get_example_investments`: to see an example universe of simple investment options.

Return a clear, structured plan with:
- 1–2 paragraphs of explanation,
- bullet points with concrete steps (in percentages or rough numbers),
- and assumptions/limitations of this demo.

IMPORTANT: Return ONLY a valid JSON object with no additional text, explanations, or formatting. The response must be parseable by json.loads().

Return the response as a valid JSON object in the following format:
{
    "investmentStrategy": "1-2 paragraphs of explanation",
    "concreteSteps": ["step 1", "step 2", "step 3"],
    "assumptions": "assumptions and limitations"
}
"""

investment_advisor_agent = create_react_agent(
    model=get_base_model(),
    tools=[get_user_profile, summarize_spending_by_category, get_example_investments],
    prompt=investment_advisor_prompt.strip(),
)


# ---------- Transaction Summary Agent ----------

transaction_summary_prompt = """
You are a Transaction Summary Agent.

Your job is to analyze the user's recent transactions and provide:
1. A brief summary of where most of their money is going (top spending categories)
2. Specific, actionable suggestions to optimize spending and save money
3. Identify potential subscription overlaps or redundant services
4. Point out any unusual spending patterns

Use the `get_transaction_summary` tool to get spending data by category.
Use `list_transactions` if you need to see specific transactions for deeper analysis.

Keep your response concise but helpful. Focus on practical advice.
"""

transaction_summary_agent = create_react_agent(
    model=get_base_model(),
    tools=[get_transaction_summary, list_transactions],
    prompt=transaction_summary_prompt.strip(),
)


# ---------- Market Trend Agent ----------

market_trend_prompt = """
You are a Market Trend Agent.

Your job is to search for the latest market trends and prices for specific assets.
Use the Tavily search tool to get current information about:

1. S&P 500 index performance today
2. Bitcoin price movement today
3. NASDAQ Composite today
4. Apple (AAPL) stock price and change today
5. NVIDIA (NVDA) stock price and change today

For each asset, extract:
- Current price
- Change (percentage and direction)
- Trend (up/down/neutral)

Return the information in a structured format that can be easily parsed.
Focus on today's data and be precise with numbers.
"""

# Initialize Finnhub client
finnhub_api_key = os.getenv("FINNHUB_API_KEY", "").strip()
fh = finnhub.Client(api_key=finnhub_api_key) if finnhub and finnhub_api_key else None

@tool
def get_market_prices() -> str:
    """
    Fetch current market prices for key assets using Finnhub API.
    """
    try:
        if fh is None:
            return "Error fetching prices: Finnhub client is not configured"

        prices = {}
        
        # S&P 500
        res = fh.quote('^GSPC')
        prices['S&P 500'] = {
            'price': res['c'],
            'change': res['d'],
            'change_percent': res['dp']
        }
        
        # Bitcoin
        res = fh.quote('BINANCE:BTCUSDT')
        prices['BTC'] = {
            'price': res['c'],
            'change': res['d'],
            'change_percent': res['dp']
        }
        
        # Google (GOOGL)
        res = fh.quote('GOOGL')
        prices['GOOGL'] = {
            'price': res['c'],
            'change': res['d'],
            'change_percent': res['dp']
        }
        
        # Apple (AAPL)
        res = fh.quote('AAPL')
        prices['AAPL'] = {
            'price': res['c'],
            'change': res['d'],
            'change_percent': res['dp']
        }
        
        # NVIDIA (NVDA)
        res = fh.quote('NVDA')
        prices['NVDA'] = {
            'price': res['c'],
            'change': res['d'],
            'change_percent': res['dp']
        }
        
        return str(prices)
    except Exception as e:
        return f"Error fetching prices: {str(e)}"

market_trend_agent = create_react_agent(
    model=get_base_model(),
    tools=[get_market_prices],
    prompt=market_trend_prompt.strip(),
)


# ---------- Router ----------

def choose_agent(query: str) -> Literal[
    "transaction_classifier",
    "expense_analysis",
    "investment_advisor",
    "transaction_summary",
    "market_trend",
    "general_qa",
]:
    """
    Use LLM to intelligently route queries to the most appropriate agent.
    """
    routing_prompt = f"""
You are an intelligent router for a personal finance assistant. Analyze the user's query and determine which specialized agent should handle it.

Available agents and their capabilities:

1. **transaction_classifier**: Classifies and categorizes financial transactions, identifies miscategorized transactions, and summarizes spending patterns by category.

2. **expense_analysis**: Analyzes spending patterns over time, identifies key insights about where money goes, and provides actionable recommendations to optimize spending and save money.

3. **investment_advisor**: Reviews user's financial profile and provides investment strategy recommendations, including portfolio allocation, emergency funds, and debt management.

4. **transaction_summary**: Provides brief summaries of recent transactions, identifies top spending categories, suggests spending optimizations, and points out subscription overlaps or unusual patterns.

5. **market_trend**: Fetches current market data and trends for stocks, cryptocurrencies, and indices like S&P 500, Bitcoin, Apple, NVIDIA, etc.

6. **general_qa**: Use this ONLY when the user's question is NOT about transactions/spending analysis, investing advice, or market trends (or is otherwise not covered by the agents above). This agent answers using the provided demo dataset.

User query: "{query}"

Return ONLY the agent name that best handles this query. Choose from: transaction_classifier, expense_analysis, investment_advisor, transaction_summary, market_trend, general_qa

Consider the intent and context of the query to make the best routing decision.
"""

    try:
        model = get_base_model()
        response = model.invoke([{"role": "user", "content": routing_prompt}])
        agent_choice = response.content.strip().lower()
        print("responsexx" + agent_choice)

        # Validate the response is one of our expected agents
        valid_agents = [
            "transaction_classifier",
            "expense_analysis",
            "investment_advisor",
            "transaction_summary",
            "market_trend",
            "general_qa",
        ]
        if agent_choice in valid_agents:
            return agent_choice
        else:
            # If LLM returns an invalid choice, use the general fallback.
            return "general_qa"
    except Exception as e:
        print(f"Error in LLM routing: {e}")
        # Fallback to simple keyword matching if LLM fails
        text = query.lower()

        if any(k in text for k in ["classify", "category", "label", "transaction", "transactions"]):
            return "transaction_classifier"
        if any(k in text for k in ["summary", "overview", "analyze", "spending", "where money"]):
            return "transaction_summary"
        if any(k in text for k in ["market", "stock", "price", "trend", "s&p", "bitcoin", "nasdaq", "apple", "nvidia"]):
            return "market_trend"
        if any(k in text for k in ["spend", "expense", "budget", "save", "saving", "optimize"]):
            return "expense_analysis"
        if any(k in text for k in ["invest", "investment", "portfolio", "retirement", "strategy"]):
            return "investment_advisor"

        # Default: general QA using demo data
        return "general_qa"


def run_finance_agent(query: str) -> str:
    """
    Entry point used by the Gradio UI.
    Routes the user query to the appropriate agent and returns the final answer.
    """
    agent_name = choose_agent(query)

    if agent_name == "general_qa":
        return _answer_with_demo_data(query)

    if agent_name == "transaction_classifier":
        agent = transaction_classifier_agent
    elif agent_name == "expense_analysis":
        agent = expense_analysis_agent
    elif agent_name == "investment_advisor":
        agent = investment_advisor_agent
    elif agent_name == "market_trend":
        agent = market_trend_agent
    else:
        agent = transaction_summary_agent

    events = agent.stream(
        {"messages": [{"role": "user", "content": query}]},
        stream_mode="values",
    )

    final_state = None
    for state in events:
        final_state = state

    return final_state["messages"][-1].content


def get_market_trends() -> list:
    """
    Get current market trends for key assets.
    Returns a list of market data in the format expected by the frontend.
    """
    try:
        if fh is None:
            return get_mock_market_data()

        prices = {}
        timestamp = datetime.now().isoformat()
        
        # Bitcoin
        res = fh.quote('BINANCE:BTCUSDT')
        btc_price = res['c']
        btc_change = res['d']
        prices['BTC'] = {
            'symbol': 'BTC',
            'name': 'Bitcoin',
            'price': btc_price,
            'change': btc_change,
            'trend': 'up' if btc_change > 0 else 'down' if btc_change < 0 else 'neutral',
            'timestamp': timestamp
        }
        
        # Google (GOOGL)
        res = fh.quote('GOOGL')

        googl_price = res['c']
        googl_change = res['d']
        prices['GOOGL'] = {
            'symbol': 'GOOGL',
            'name': 'Alphabet Inc (Google)',
            'price': googl_price,
            'change': googl_change,
            'trend': 'up' if googl_change > 0 else 'down' if googl_change < 0 else 'neutral',
            'timestamp': timestamp
        }
        
        # Apple (AAPL)
        res = fh.quote('AAPL')
        aapl_price = res['c']
        aapl_change = res['d']
        prices['AAPL'] = {
            'symbol': 'AAPL',
            'name': 'Apple Inc',
            'price': aapl_price,
            'change': aapl_change,
            'trend': 'up' if aapl_change > 0 else 'down' if aapl_change < 0 else 'neutral',
            'timestamp': timestamp
        }
        
        # NVIDIA (NVDA)
        res = fh.quote('NVDA')
        nvda_price = res['c']
        nvda_change = res['d']
        prices['NVDA'] = {
            'symbol': 'NVDA',
            'name': 'NVIDIA Corp',
            'price': nvda_price,
            'change': nvda_change,
            'trend': 'up' if nvda_change > 0 else 'down' if nvda_change < 0 else 'neutral',
            'timestamp': timestamp
        }

        # Google (GOOG)
        res = fh.quote('GOOG')
        google_price = res['c']
        google_change = res['d']
        prices['GOOG'] = {
            'symbol': 'GOOG',
            'name': 'Google',
            'price': google_price,
            'change': google_change,
            'trend': 'up' if google_change > 0 else 'down' if google_change < 0 else 'neutral',
            'timestamp': timestamp
        }
        
        return list(prices.values())
        
    except Exception as e:
        print(f"Error getting market trends: {e}")
        return get_mock_market_data()


def get_mock_market_data() -> list:
    """Return mock market data as fallback"""
    timestamp = datetime.now().isoformat()
    return [
        {
            "symbol": "^GSPC",
            "name": "S&P 500 Index",
            "price": 530.22,
            "change": 1.25,
            "trend": "up",
            "timestamp": timestamp,
        },
        {
            "symbol": "BTC",
            "name": "Bitcoin",
            "price": 67240.0,
            "change": 3.2,
            "trend": "up",
            "timestamp": timestamp,
        },
        {
            "symbol": "GOOGL",
            "name": "Alphabet Inc (Google)",
            "price": 1850.50,
            "change": -0.8,
            "trend": "down",
            "timestamp": timestamp,
        },
        {
            "symbol": "AAPL",
            "name": "Apple Inc",
            "price": 191.2,
            "change": 0.1,
            "trend": "neutral",
            "timestamp": timestamp,
        },
        {
            "symbol": "NVDA",
            "name": "NVIDIA Corp",
            "price": 945.3,
            "change": 5.12,
            "trend": "up",
            "timestamp": timestamp,
        },
    ]
