# app.py
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents import run_finance_agent, get_market_trends, get_base_model
import uvicorn
import pandas as pd
import json
import re
from tools import transactions_df, user_profile, CATEGORIES
from sample_data import user_accounts

app = FastAPI(title="FinPal")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str


class InvestmentAdviceRequest(BaseModel):
    riskTolerance: str
    goals: str

@app.post("/query")
async def process_query(request: QueryRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    try:
        response = run_finance_agent(request.query)

        # Check if response is JSON and summarize it into human-readable text
        try:
            # Try to parse as JSON
            json_data = json.loads(response)

            # If it's JSON, use LLM to summarize into human-readable text
            summarization_prompt = f"""
You are a helpful financial assistant. The following is structured data from a financial analysis. Please summarize this information into clear, human-readable text that would be helpful for a user.

Data: {json.dumps(json_data, indent=2)}

Please provide a natural, conversational summary that explains the key insights and recommendations in an easy-to-understand way.
"""

            model = get_base_model()
            llm_response = model.invoke([{"role": "user", "content": summarization_prompt}])
            human_readable_response = llm_response.content.strip()

            return {"response": human_readable_response}

        except json.JSONDecodeError:
            # If it's not JSON, return the response as-is
            return {"response": response}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

@app.get("/api/profile")
async def get_profile():
    """Get user financial profile"""
    return {
        "accounts": user_accounts,
        "transactions": [],  # Will be populated by /api/transactions
        "monthlyIncome": user_profile["monthly_income_after_tax"],
        "riskTolerance": user_profile["risk_tolerance"],
        "goals": user_profile["goals"],
    }

@app.get("/api/transactions")
async def get_transactions(page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100)):
    """Get paginated transactions"""
    # Convert to list of dicts
    transactions = []
    for _, row in transactions_df.iterrows():
        transactions.append({
            "id": f"t{len(transactions) + 1}",
            "date": row["date"].date().isoformat(),
            "description": row["description"],
            "amount": float(row["amount"]),
            "category": row["raw_category"],
            "institution": row["account"],
            "confidence": 0.95,  # Mock confidence
            "isAnomaly": abs(row["amount"]) > 1000 if row["amount"] < 0 else False,
            "anomalyReason": "Large purchase outside normal spending pattern" if abs(row["amount"]) > 1000 and row["amount"] < 0 else None,
        })

    # Sort by date descending
    transactions.sort(key=lambda x: x["date"], reverse=True)

    # Paginate
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_transactions = transactions[start_idx:end_idx]

    return {
        "transactions": paginated_transactions,
        "total": len(transactions),
        "page": page,
        "limit": limit,
        "totalPages": (len(transactions) + limit - 1) // limit,
    }

@app.get("/api/categories")
async def get_categories():
    """Get spending categories with totals"""
    df = transactions_df.copy()

    # Spending only (negative amounts)
    spend_df = df[df["amount"] < 0].copy()

    # Calculate totals by category
    cat_totals = spend_df.groupby("raw_category")["amount"].sum().abs().to_dict()

    # Calculate percentages
    total_spending = sum(cat_totals.values())
    categories = []
    for cat in CATEGORIES:
        amount = cat_totals.get(cat, 0)
        percentage = (amount / total_spending * 100) if total_spending > 0 else 0
        categories.append({
            "name": cat,
            "amount": amount,
            "percentage": round(percentage, 1),
        })

    return {"categories": categories}

@app.get("/api/markets")
async def get_markets():
    """Get market data"""
    market_data = get_market_trends()
    return {"assets": market_data}


def _build_market_analysis(assets: list[dict]) -> dict:
    if not assets:
        return {
            "sentiment": "Neutral",
            "takeaway": "No market data available.",
            "action": "Try again in a moment.",
        }

    up_assets = [a for a in assets if a.get("trend") == "up"]
    down_assets = [a for a in assets if a.get("trend") == "down"]
    neutral_assets = [a for a in assets if a.get("trend") == "neutral"]

    total = max(len(assets), 1)
    breadth = (len(up_assets) - len(down_assets)) / total

    if breadth >= 0.4:
        sentiment = "Bullish"
    elif breadth <= -0.4:
        sentiment = "Bearish"
    else:
        sentiment = "Mixed"

    def _abs_change(a: dict) -> float:
        try:
            return abs(float(a.get("change", 0.0)))
        except Exception:
            return 0.0

    biggest_mover = max(assets, key=_abs_change)
    biggest_gainer = max(assets, key=lambda a: float(a.get("change", 0.0) or 0.0))
    biggest_loser = min(assets, key=lambda a: float(a.get("change", 0.0) or 0.0))

    def _fmt_move(a: dict) -> str:
        symbol = a.get("symbol", "?")
        change = float(a.get("change", 0.0) or 0.0)
        price = float(a.get("price", 0.0) or 0.0)
        return f"{symbol} ({change:+.2f} to {price:,.2f})"

    takeaway = (
        f"Breadth is {len(up_assets)} up / {len(down_assets)} down"
        + (f" / {len(neutral_assets)} flat" if neutral_assets else "")
        + f". Biggest move: {_fmt_move(biggest_mover)}. "
        + f"Leaders/laggards: {_fmt_move(biggest_gainer)} vs {_fmt_move(biggest_loser)}."
    )

    if sentiment == "Bullish":
        action = (
            "Stay disciplined: keep core index exposure, consider trimming outsized winners, "
            "and rebalance back to targets to avoid concentration risk."
        )
    elif sentiment == "Bearish":
        action = (
            "Prioritize risk control: rebalance toward targets, maintain liquidity, "
            "and consider dollar-cost averaging rather than chasing short-term moves."
        )
    else:
        action = (
            "Treat this as mixed signals: keep diversification high, avoid overreacting to a single mover, "
            "and rebalance toward your long-term allocation."
        )

    timestamp = None
    for asset in assets:
        if asset.get("timestamp"):
            timestamp = asset["timestamp"]
            break

    return {
        "sentiment": sentiment,
        "takeaway": takeaway,
        "action": action,
        "timestamp": timestamp,
    }


def _build_market_analysis_with_llm(assets: list[dict]) -> dict | None:
    """Use the LLM to generate a more natural market synthesis.

    Returns None if the LLM call or JSON parsing fails.
    """
    if not assets:
        return None

    # Keep input compact and stable.
    compact_assets = [
        {
            "symbol": a.get("symbol"),
            "name": a.get("name"),
            "price": a.get("price"),
            "change": a.get("change"),
            "trend": a.get("trend"),
        }
        for a in assets
    ]

    prompt = f"""
You are a market analyst writing a concise, high-signal market synthesis.

You are given market snapshots (symbol, name, price, change, trend). Use ONLY this data.

Goal:
- Produce a JSON object with: sentiment, takeaway, action.

Rules:
- sentiment must be one of: Bullish, Bearish, Mixed.
- takeaway must be ONE sentence and should read like this style:
  "NVIDIA and Bitcoin are driving strong performance, offsetting NASDAQ weakness and signaling high-conviction growth in semiconductors and digital assets."
  (Drivers + offset + what it signals.)
- action must be ONE sentence: a practical portfolio action aligned to the sentiment.
- No markdown, no extra commentary. Return JSON only.

Market data (JSON):
{json.dumps(compact_assets, ensure_ascii=False)}
""".strip()

    try:
        model = get_base_model()
        response = model.invoke([{"role": "user", "content": prompt}])
        text = (response.content or "").strip()

        try:
            parsed = json.loads(text)
        except Exception:
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if not match:
                return None
            parsed = json.loads(match.group())

        if not isinstance(parsed, dict):
            return None

        sentiment = str(parsed.get("sentiment", "")).strip()
        takeaway = str(parsed.get("takeaway", "")).strip()
        action = str(parsed.get("action", "")).strip()
        if sentiment not in {"Bullish", "Bearish", "Mixed"}:
            return None
        if not takeaway or not action:
            return None

        return {
            "sentiment": sentiment,
            "takeaway": takeaway,
            "action": action,
        }
    except Exception:
        return None


@app.get("/api/market-analysis")
async def get_market_analysis():
    """Get a derived market sentiment summary from the same data used in /api/markets."""
    assets = get_market_trends() or []

    llm_summary = _build_market_analysis_with_llm(assets)
    summary = llm_summary if llm_summary else _build_market_analysis(assets)

    timestamp = None
    for asset in assets:
        if asset.get("timestamp"):
            timestamp = asset["timestamp"]
            break

    summary["timestamp"] = summary.get("timestamp") or timestamp
    return summary

@app.get("/api/analyze-spending")
async def analyze_spending():
    """Get AI analysis of spending patterns"""
    try:
        analysis = run_finance_agent("Analyze recent transactions and provide insights on spending patterns with suggestions to optimize and save money.")
        print("Raw analysis response:", analysis)
        # Parse the JSON response
        import json
        import re
        
        # Try to extract JSON from the response (in case there's extra text)
        json_match = re.search(r'\{.*\}', analysis, re.DOTALL)
        if json_match:
            json_str = json_match.group()
            parsed_analysis = json.loads(json_str)
            return parsed_analysis
        else:
            # If no JSON found, try parsing the whole response
            parsed_analysis = json.loads(analysis)
            return parsed_analysis
    except json.JSONDecodeError as e:
        print(f"JSON parsing failed: {e}")
        print(f"Response was: {analysis}")
        # Fallback if not JSON
        return {
            "transactionCategories": [{"categoryName": "Error", "amount": 0, "breakdown": "Unable to parse analysis"}],
            "observations": [{"summary": "Analysis Error", "details": "Unable to parse the AI response"}],
            "optimizationSuggestions": [{"summary": "Contact Support", "details": "Please try again or contact support if the issue persists"}]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    
@app.get("/api/investment-advisor")
async def investment_advisor():
    """Get investment advice"""
    try:
        investment_advice = run_finance_agent("Propose an investment strategy")
        print("Raw investment advice response:", investment_advice)
        # Parse the JSON response
        import json
        import re
        
        # Try to extract JSON from the response (in case there's extra text)
        json_match = re.search(r'\{.*\}', investment_advice, re.DOTALL)
        if json_match:
            json_str = json_match.group()
            parsed_advice = json.loads(json_str)
            return parsed_advice
        else:
            # If no JSON found, try parsing the whole response
            parsed_advice = json.loads(investment_advice)
            return parsed_advice
    except json.JSONDecodeError as e:
        print(f"JSON parsing failed for investment advice: {e}")
        print(f"Response was: {investment_advice}")
        # Fallback if not JSON
        return {
            "investmentStrategy": investment_advice or "Unable to generate investment strategy", 
            "concreteSteps": ["Unable to parse concrete steps"], 
            "assumptions": "Unable to parse assumptions"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Investment advice failed: {str(e)}")


def _build_personalized_investment_advice_with_llm(
    *,
    risk_tolerance: str,
    goals: str,
    profile: dict,
    stats: dict,
    top_categories: list[dict],
) -> dict | None:
    """Generate personalized investment advice from user inputs + computed stats.

    Returns None if the LLM call or JSON parsing/validation fails.
    """
    allowed = {"conservative", "moderate", "aggressive"}
    if risk_tolerance not in allowed:
        return None

    compact_context = {
        "monthlyIncome": profile.get("monthlyIncome"),
        "accounts": [
            {
                "type": a.get("type"),
                "name": a.get("name"),
                "balance": a.get("balance"),
                "creditLimit": a.get("creditLimit"),
            }
            for a in (profile.get("accounts") or [])
        ],
        "dashboardStats": stats,
        "topSpendingCategories": top_categories[:5],
        "userInputs": {
            "riskTolerance": risk_tolerance,
            "financialGoals": goals,
        },
    }

    prompt = f"""
You are a fiduciary-style personal finance assistant.

Use ONLY the JSON context below.

Task:
- Create a practical investment strategy aligned to the user's risk tolerance and goals.
- Consider emergency fund needs, credit utilization/debt prioritization, and diversification.

Output rules:
- Return ONLY valid JSON with this exact shape (no markdown, no extra keys):
{{
  \"investmentStrategy\": \"1-2 short paragraphs\",
  \"concreteSteps\": [\"step 1\", \"step 2\", \"step 3\", \"step 4\"],
  \"assumptions\": \"short assumptions/limitations\"
}}

Style:
- Concrete steps should include approximate percentages and/or dollar ranges.
- Keep it actionable and non-judgmental.

Context (JSON):
{json.dumps(compact_context, ensure_ascii=False)}
""".strip()

    try:
        model = get_base_model()
        response = model.invoke([{"role": "user", "content": prompt}])
        raw = (response.content or "").strip()

        match = re.search(r"\{.*\}", raw, re.DOTALL)
        json_str = match.group(0) if match else raw
        parsed = json.loads(json_str)

        if not isinstance(parsed, dict):
            return None
        investment_strategy = str(parsed.get("investmentStrategy", "")).strip()
        concrete_steps = parsed.get("concreteSteps")
        assumptions = str(parsed.get("assumptions", "")).strip()

        if not investment_strategy or not assumptions:
            return None
        if not isinstance(concrete_steps, list) or len(concrete_steps) == 0:
            return None

        normalized_steps = [str(s).strip() for s in concrete_steps if str(s).strip()]
        if len(normalized_steps) == 0:
            return None

        return {
            "investmentStrategy": investment_strategy,
            "concreteSteps": normalized_steps[:6],
            "assumptions": assumptions,
        }
    except Exception:
        return None


def _fallback_personalized_investment_advice(
    *,
    risk_tolerance: str,
    goals: str,
    stats: dict,
) -> dict:
    rt = risk_tolerance
    if rt not in {"conservative", "moderate", "aggressive"}:
        rt = "moderate"

    total_cash = float(stats.get("totalCash", 0) or 0)
    credit_usage = float(stats.get("creditUsagePercentage", 0) or 0)
    total_debt = float(stats.get("totalDebt", 0) or 0)
    total_investments = float(stats.get("totalInvestments", 0) or 0)

    if rt == "conservative":
        target = "~30–50% stocks / ~50–70% bonds/cash"
    elif rt == "aggressive":
        target = "~85–95% stocks / ~5–15% bonds/cash"
    else:
        target = "~60–80% stocks / ~20–40% bonds/cash"

    investment_strategy = (
        f"Based on a {rt} risk tolerance and your goals (\"{goals}\"), focus on building a resilient base "
        f"and then investing consistently toward a diversified long-term allocation ({target}). "
        f"Right now you have about ${total_cash:,.0f} cash and about ${total_investments:,.0f} invested."
    )

    steps = [
        "Confirm an emergency fund target (e.g., 3–6 months of essentials); keep it in a high-yield savings account.",
        f"If you carry high-interest debt (especially credit cards), prioritize payoff before increasing risk assets (credit usage is ~{credit_usage:.1f}%).",
        f"Set up automated investing each month (even $100–$500) into low-cost index ETFs aligned to {target}.",
        "Rebalance quarterly or when allocations drift by ~5–10 percentage points.",
    ]

    if total_debt > 0:
        steps.insert(2, "Review interest rates: pay down any debt above ~7–10% APR before adding more to equities.")

    assumptions = (
        "Demo assumptions: no exact APRs, tax situation, employer match, or monthly expenses provided. "
        "Share those details for a more precise plan."
    )

    return {
        "investmentStrategy": investment_strategy,
        "concreteSteps": steps[:6],
        "assumptions": assumptions,
        "note": "LLM generation failed; returned deterministic fallback.",
    }


@app.post("/api/investment-advice")
async def get_personalized_investment_advice(request: InvestmentAdviceRequest):
    """Get personalized investment advice based on user-selected risk tolerance and goals."""
    risk_tolerance = (request.riskTolerance or "").strip().lower()
    goals = (request.goals or "").strip()

    if risk_tolerance not in {"conservative", "moderate", "aggressive"}:
        raise HTTPException(status_code=400, detail="riskTolerance must be conservative, moderate, or aggressive")
    if not goals:
        raise HTTPException(status_code=400, detail="goals cannot be empty")

    profile = await get_profile()
    stats = await get_dashboard_stats()
    categories_payload = await get_categories()
    top_categories = (categories_payload.get("categories") or [])

    llm_result = _build_personalized_investment_advice_with_llm(
        risk_tolerance=risk_tolerance,
        goals=goals,
        profile=profile,
        stats=stats,
        top_categories=top_categories,
    )
    if llm_result:
        return llm_result
    return _fallback_personalized_investment_advice(
        risk_tolerance=risk_tolerance,
        goals=goals,
        stats=stats,
    )

@app.get("/api/dashboard-stats")
async def get_dashboard_stats():
    """Get dashboard statistics: total cash, credit usage, total debt, total investments"""
    profile = await get_profile()

    # Calculate total cash (checking accounts)
    total_cash = sum(
        account["balance"]
        for account in profile["accounts"]
        if account["type"] == "checking"
    )

    # Calculate credit card usage percentage
    credit_cards = [
        account for account in profile["accounts"]
        if account["type"] == "credit_card"
    ]

    total_credit_used = sum(abs(card["balance"]) for card in credit_cards)
    total_credit_limit = sum(card.get("creditLimit", 0) for card in credit_cards)
    credit_usage_percentage = (
        (total_credit_used / total_credit_limit * 100) if total_credit_limit > 0 else 0
    )

    # Calculate total debt (mortgage + car loan + personal loan)
    total_debt = sum(
        account["balance"]
        for account in profile["accounts"]
        if account["type"] in ["mortgage", "car_loan", "personal_loan"]
    )

    # Calculate total investments (investment + retirement accounts)
    total_investments = sum(
        account["balance"]
        for account in profile["accounts"]
        if account["type"] in ["investment", "retirement"]
    )

    return {
        "totalCash": round(total_cash, 2),
        "creditUsagePercentage": round(credit_usage_percentage, 1),
        "totalDebt": round(total_debt, 2),
        "totalInvestments": round(total_investments, 2),
    }


@app.get("/api/smart-insights")
async def get_smart_insights():
    """Get AI-generated insight cards based on dashboard stats only."""
    stats = await get_dashboard_stats()

    prompt = f"""
You are a personal finance assistant.

Given ONLY these dashboard metrics:
- Total Cash: {stats['totalCash']}
- Credit Usage Percentage: {stats['creditUsagePercentage']}
- Total Debt: {stats['totalDebt']}
- Total Investments: {stats['totalInvestments']}

Generate 3 to 5 concise insight cards for a dashboard.

Rules:
- Each insight MUST be actionable and based on the numbers above.
- Use clear, non-judgmental language.
- Keep descriptions to 1–2 sentences.
- Set impact to one of: high, medium, low.
- If you need missing info (e.g., APRs, monthly expenses), mention the missing info as a short question inside the description.

Return ONLY valid JSON in this exact shape:
{{
  "insights": [
    {{"title": "...", "description": "...", "impact": "high|medium|low"}}
  ]
}}
""".strip()

    try:
        model = get_base_model()
        llm_response = model.invoke([{"role": "user", "content": prompt}])
        raw = (llm_response.content or "").strip()

        # Extract JSON if the model returns extra text
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        json_str = match.group(0) if match else raw
        parsed = json.loads(json_str)

        insights = parsed.get("insights")
        if not isinstance(insights, list):
            raise ValueError("Invalid insights format")

        # Lightweight validation / normalization
        normalized = []
        for item in insights:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title", "")).strip()
            description = str(item.get("description", "")).strip()
            impact = str(item.get("impact", "medium")).strip().lower()
            if impact not in ["high", "medium", "low"]:
                impact = "medium"
            if title and description:
                normalized.append({"title": title, "description": description, "impact": impact})

        if len(normalized) == 0:
            raise ValueError("No valid insights")

        return {"insights": normalized[:5]}

    except Exception as e:
        # Deterministic fallback if LLM fails
        credit_usage = float(stats.get("creditUsagePercentage", 0) or 0)
        total_cash = float(stats.get("totalCash", 0) or 0)
        total_debt = float(stats.get("totalDebt", 0) or 0)
        total_investments = float(stats.get("totalInvestments", 0) or 0)

        fallback = []
        if credit_usage >= 30:
            fallback.append({
                "title": "Credit utilization is elevated",
                "description": "Your credit usage is above ~30%, which can impact your credit score. Consider paying down balances before the statement close date—are you paying cards in full each month?",
                "impact": "high" if credit_usage >= 50 else "medium",
            })
        else:
            fallback.append({
                "title": "Credit utilization looks healthy",
                "description": "Your credit usage is relatively low. To keep it stable, set autopay and consider paying before statement close if balances spike.",
                "impact": "low",
            })

        fallback.append({
            "title": "Cash buffer check",
            "description": f"You have about ${total_cash:,.0f} in cash. If you share your monthly essential expenses, I can estimate how many months of emergency fund coverage that represents.",
            "impact": "medium",
        })

        fallback.append({
            "title": "Debt vs investing balance",
            "description": f"Total debt is about ${total_debt:,.0f} and investments are about ${total_investments:,.0f}. If any debt is high-interest (especially credit cards), prioritize that before accelerating investing.",
            "impact": "medium" if total_debt > 0 else "low",
        })

        return {"insights": fallback[:5], "note": f"LLM insight generation failed: {str(e)}"}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)
