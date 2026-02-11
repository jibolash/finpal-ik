---
title: Finpal
emoji: 😻
colorFrom: gray
colorTo: blue
sdk: docker
pinned: false
short_description: A Personal Finance Optimization Agent
---

# Personal Finance Optimization Agent

A **multi-agent** REST API built with **LangGraph**, **LangChain**, and **FastAPI**, deployed on **Hugging Face Spaces**.

It simulates a personal finance assistant using **demo data**. In a production app, these data would be obtained from the user and APIs that link to financial information e.g Plaid

## Agents

The system uses three specialized agents:

1. **Transaction Classifier Agent**
   - Categorizes transactions into high-level buckets (housing, groceries, dining out, etc.)
   - Spots patterns and potential misclassifications.

2. **Expense Analysis Agent**
   - Analyzes spending by category and month.
   - Highlights 3–5 key insights and suggests ways to optimize.

3. **Investment Advisor Agent**
   - Reads a user profile (income, goals, risk tolerance, existing contributions).
   - Suggests a simple, high-level investment strategy based on the profile and cash flow.

Also uses a lightweight **router** to decide which agent to call based on the user's question.

## Tech Stack

- **LangGraph** – for building ReAct-style agents with tools
- **OpenAI API** - LLM, (OPENAI_API_KEY needs to be set as a secret in Space settings)
- **LangChain + langchain-openai** – LLM wrapper
- **FastAPI** – REST API framework
- **Pandas**

## Running Locally

```bash
source venv/bin/activate to start virtual environment
pip install -r requirements.txt
export OPENAI_API_KEY=your_key_here
python app.py
```

The API will be available at `http://localhost:3000`

## API Usage

Send a POST request to `/query` with JSON body:

```json
{
  "query": "Analyze my spending and suggest where I can cut back"
}
```

Response:

```json
{
  "response": "Based on your spending data..."
}
```
