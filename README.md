# FinPal

This repository contains two projects:

- **finpal**: Personal Finance Optimization Agent (FastAPI + LangGraph/LangChain)
- **finpal-ui**: FinPal web UI (React + Vite)

## Repository Structure

- `finpal/` — backend API and multi-agent system
- `finpal-ui/` — frontend web app

---

## Backend: finpal

### Overview

A **multi-agent** REST API built with **LangGraph**, **LangChain**, and **FastAPI**, deployed on **Hugging Face Spaces**. It simulates a personal finance assistant using **demo data**. In a production app, these data would be obtained from the user and APIs that link to financial information (e.g., Plaid).

### Agents

1. **Transaction Classifier Agent**
   - Categorizes transactions into high-level buckets (housing, groceries, dining out, etc.)
   - Spots patterns and potential misclassifications.

2. **Expense Analysis Agent**
   - Analyzes spending by category and month.
   - Highlights 3–5 key insights and suggests ways to optimize.

3. **Investment Advisor Agent**
   - Reads a user profile (income, goals, risk tolerance, existing contributions).
   - Suggests a simple, high-level investment strategy based on the profile and cash flow.

A **router** decides which agent to call based on the user’s question.

### Tech Stack

- **LangGraph** – ReAct-style agent orchestration
- **OpenAI API** – LLM (set `OPENAI_API_KEY`)
- **LangChain + langchain-openai** – LLM wrapper
- **FastAPI** – REST API framework
- **Pandas**

### Running Locally

```bash
source venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=your_key_here
python app.py
```

API will be available at http://localhost:3000

### API Usage

Base URL (local): http://localhost:3000

#### Core routes

- **POST** `/query` — Natural-language query to the agent.
  - Body:
    ```json
    { "query": "Analyze my spending and suggest where I can cut back" }
    ```
  - Response:
    ```json
    { "response": "Based on your spending data..." }
    ```

#### Data & dashboard routes

- **GET** `/api/profile` — User profile, accounts, and goals.
- **GET** `/api/transactions?page=1&limit=20` — Paginated transactions.
- **GET** `/api/categories` — Category totals and percentages.
- **GET** `/api/dashboard-stats` — Cash, credit usage, debt, investments.
- **GET** `/api/smart-insights` — AI insight cards for dashboard metrics.

#### Markets & analysis routes

- **GET** `/api/markets` — Market snapshot data.
- **GET** `/api/market-analysis` — Derived market sentiment summary.
- **GET** `/api/analyze-spending` — AI spending analysis.
- **GET** `/api/investment-advisor` — General investment advice.

#### Personalized advice route

- **POST** `/api/investment-advice` — Personalized advice by risk tolerance and goals.
  - Body:
    ```json
    { "riskTolerance": "moderate", "goals": "Retire in 20 years" }
    ```

---

## Frontend: finpal-ui

### Tech Stack

- **Frontend**: HTML, CSS, TypeScript, React, Vite
- **Backend**: Node.js, Express
- **Movie Generation API**: OpenAI

### Prerequisites

- [Node.js](https://nodejs.org/) (v18.16.1 or higher)

### Installation

```bash
npm install
```

### Run the App

```bash
npm run dev
```

### Usage

Visit http://localhost:5173/
