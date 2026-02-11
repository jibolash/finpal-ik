export type TransactionCategory =
  | "housing"
  | "groceries"
  | "dining_out"
  | "childcare"
  | "utilities"
  | "transportation"
  | "entertainment"
  | "shopping"
  | "healthcare"
  | "income";

export interface Transaction {
  id: string;
  date: string;
  description: string;
  amount: number;
  category: TransactionCategory;
  institution: string;
  isAnomaly?: boolean;
  anomalyReason?: string;
  confidence: number;
}

export interface Account {
  id: string;
  name: string;
  type: "checking" | "savings" | "investment" | "retirement" | "credit_card";
  balance: number;
  institution: string;
  lastSync: string;
}

export interface FinancialProfile {
  accounts: Account[];
  transactions: Transaction[];
  monthlyIncome: number;
  riskTolerance: "low" | "medium" | "high";
  goals: string[];
}

export interface MarketAsset {
  symbol: string;
  name: string;
  price: number;
  change: number;
  trend: "up" | "down" | "neutral";
  timestamp: string;
}
