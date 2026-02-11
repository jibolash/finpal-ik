import { FinancialProfile, Transaction, MarketAsset } from "./types";

function createRequest(path: string, init: RequestInit = {}): Request {
  const origin = `${import.meta.env.VITE_SERVER_URL || "http://localhost:3000"}`;

  const url = `${origin}${path}`;
  init.headers = {
    ...init.headers,
    "Content-Type": "application/json",
  };
  return new Request(url, init);
}

export const FinPalApi = {
  async getProfile(): Promise<FinancialProfile> {
    const request = createRequest("/api/profile");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch profile");
    }
    const data = await response.json();
    return data;
  },

  async getTransactions(
    page: number = 1,
    limit: number = 20,
  ): Promise<{
    transactions: Transaction[];
    total: number;
    page: number;
    limit: number;
    totalPages: number;
  }> {
    const request = createRequest(
      `/api/transactions?page=${page}&limit=${limit}`,
    );
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch transactions");
    }
    return await response.json();
  },

  async getCategories(): Promise<{
    categories: Array<{
      name: string;
      amount: number;
      percentage: number;
    }>;
  }> {
    const request = createRequest("/api/categories");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch categories");
    }
    return await response.json();
  },

  async getMarkets(): Promise<{
    assets: MarketAsset[];
  }> {
    const request = createRequest("/api/markets");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch markets");
    }
    return await response.json();
  },

  async getMarketAnalysis(): Promise<{
    sentiment: string;
    takeaway: string;
    action: string;
    timestamp?: string | null;
  }> {
    const request = createRequest("/api/market-analysis");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch market analysis");
    }
    return await response.json();
  },

  async analyzeSpending(): Promise<{
    transactionCategories: string[];
    observations: string[];
    optimizationSuggestions: string[];
  }> {
    const request = createRequest("/api/analyze-spending");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to analyze spending");
    }
    return await response.json();
  },

  async getInvestmentAdvice(): Promise<{
    investmentStrategy: string;
    concreteSteps: string[];
    assumptions: string;
  }> {
    const request = createRequest("/api/investment-advisor");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to get investment advice");
    }
    return await response.json();
  },

  async getPersonalizedInvestmentAdvice(
    riskTolerance: "conservative" | "moderate" | "aggressive",
    goals: string,
  ): Promise<{
    investmentStrategy: string;
    concreteSteps: string[];
    assumptions: string;
  }> {
    const request = createRequest("/api/investment-advice", {
      method: "POST",
      body: JSON.stringify({ riskTolerance, goals }),
    });
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to get personalized investment advice");
    }
    return await response.json();
  },

  async getDashboardStats(): Promise<{
    totalCash: number;
    creditUsagePercentage: number;
    totalDebt: number;
    totalInvestments: number;
  }> {
    const request = createRequest("/api/dashboard-stats");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch dashboard stats");
    }
    return await response.json();
  },

  async getSmartInsights(): Promise<{
    insights: Array<{
      title: string;
      description: string;
      impact: "high" | "medium" | "low";
    }>;
  }> {
    const request = createRequest("/api/smart-insights");
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to fetch smart insights");
    }
    return await response.json();
  },

  async queryAgent(query: string): Promise<{
    response: string;
  }> {
    const request = createRequest("/query", {
      method: "POST",
      body: JSON.stringify({ query }),
    });
    const response = await fetch(request);
    if (!response.ok) {
      throw new Error("Failed to query agent");
    }
    return await response.json();
  },
};
