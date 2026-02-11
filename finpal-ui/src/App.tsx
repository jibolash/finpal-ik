import React, { useState, useEffect, useRef } from "react";
import { FinPalApi } from "./api";
import { FinancialProfile, Transaction, MarketAsset } from "./types";
import { OverviewTab } from "./components/OverviewTab";
import { TransactionsTab } from "./components/TransactionsTab";
import { InvestingTab } from "./components/InvestingTab";
import { MarketsTab } from "./components/MarketsTab";

import {
  Wallet,
  TrendingDown,
  CreditCard,
  ChevronRight,
  MessageSquare,
  LayoutDashboard,
  ListOrdered,
  PiggyBank,
  Globe,
  CircleDollarSign,
} from "lucide-react";

const COLORS = [
  "#6366f1",
  "#8b5cf6",
  "#ec4899",
  "#f43f5e",
  "#f97316",
  "#eab308",
  "#22c55e",
  "#06b6d4",
];

type TabType =
  | "overview"
  | "transactions"
  | "expenses"
  | "investing"
  | "markets";

type TransactionsSubTab = "analysis" | "history";

type InsightImpact = "high" | "medium" | "low";

type SmartInsight = {
  title: string;
  description: string;
  impact: InsightImpact;
};

type MarketAnalysis = {
  sentiment: string;
  takeaway: string;
  action: string;
  timestamp?: string | null;
};

type RiskTolerance = "conservative" | "moderate" | "aggressive";

type IconComponent = React.ComponentType<{
  size?: string | number;
  className?: string;
}>;

type StatCardProps = {
  title: string;
  value: string;
  icon: IconComponent;
  trend?: number;
  color: string;
};

// Helper Components
const StatCard = ({
  title,
  value,
  icon: Icon,
  trend,
  color,
}: StatCardProps) => (
  <div className="bg-white p-5 rounded-2xl shadow-sm border border-slate-100 flex flex-col justify-between">
    <div className="flex items-center justify-between mb-3">
      <div className={`p-2.5 rounded-xl bg-${color}-50 text-${color}-600`}>
        <Icon size={20} />
      </div>
      {trend !== undefined && (
        <span
          className={`text-xs font-semibold px-2 py-1 rounded-full ${trend > 0 ? "bg-green-50 text-green-600" : "bg-red-50 text-red-600"}`}
        >
          {trend > 0 ? "+" : ""}
          {trend}%
        </span>
      )}
    </div>
    <div>
      <p className="text-slate-500 text-xs font-medium uppercase tracking-wider">
        {title}
      </p>
      <h3 className="text-xl font-bold text-slate-900 mt-0.5">{value}</h3>
    </div>
  </div>
);

// Helper function to convert markdown to HTML
const formatMarkdown = (text: string) => {
  return (
    text
      // Convert **bold** to <strong>bold</strong>
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      // Convert ### Heading to line break + bold heading
      .replace(/^### (.*$)/gm, "<br/><strong>$1</strong>")
      // Convert ## Heading to line break + bold heading
      .replace(/^## (.*$)/gm, "<br/><strong>$1</strong>")
      // Convert # Heading to line break + bold heading
      .replace(/^# (.*$)/gm, "<br/><strong>$1</strong>")
  );
};

const App: React.FC = () => {
  const [profile, setProfile] = useState<FinancialProfile | null>(null);
  const [marketData, setMarketData] = useState<MarketAsset[]>([]);
  const [marketAnalysis, setMarketAnalysis] = useState<MarketAnalysis | null>(
    null,
  );
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [spendingAnalysis, setSpendingAnalysis] = useState<{
    categories: Array<{ name: string; value: number }>;
    observations: string[];
    optimizations: string[];
  }>({
    categories: [],
    observations: [],
    optimizations: [],
  });
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [expenseAnalysis, setExpenseAnalysis] = useState<{
    transactionCategories: string[];
    observations: string[];
    optimizationSuggestions: string[];
  } | null>(null);
  const [expenseAnalysisLoading, setExpenseAnalysisLoading] = useState(false);
  const [investmentAdvice, setInvestmentAdvice] = useState<{
    investmentStrategy: string;
    concreteSteps: string[];
    assumptions: string;
  } | null>(null);
  const [investmentAdviceLoading, setInvestmentAdviceLoading] = useState(false);
  const [riskTolerance, setRiskTolerance] = useState<RiskTolerance>("moderate");
  const [financialGoals, setFinancialGoals] = useState<string>("");
  const [investmentFormError, setInvestmentFormError] = useState<string | null>(
    null,
  );
  const [insights, setInsights] = useState<SmartInsight[]>([]);
  const [activeTab, setActiveTab] = useState<TabType>("overview");
  const [transactionsSubTab, setTransactionsSubTab] =
    useState<TransactionsSubTab>("analysis");
  const [chatMessages, setChatMessages] = useState<
    { role: "user" | "ai"; text: string }[]
  >([
    {
      role: "ai",
      text: "Hello! I'm FinPal AI. Ask me anything about your spending, investments, or financial goals!",
    },
  ]);
  const [userInput, setUserInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [dashboardStats, setDashboardStats] = useState<{
    totalCash: number;
    creditUsagePercentage: number;
    totalDebt: number;
    totalInvestments: number;
  } | null>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [
          profileData,
          marketDataResp,
          marketAnalysisData,
          transactionsData,
          dashboardStatsData,
          smartInsightsData,
        ] = await Promise.all([
          FinPalApi.getProfile(),
          FinPalApi.getMarkets(),
          FinPalApi.getMarketAnalysis(),
          FinPalApi.getTransactions(1, 20),
          FinPalApi.getDashboardStats(),
          FinPalApi.getSmartInsights(),
        ]);

        setProfile(profileData);
        setMarketData(marketDataResp.assets);
        setMarketAnalysis(marketAnalysisData);
        setTransactions(transactionsData.transactions);
        setTotalPages(transactionsData.totalPages);
        setDashboardStats(dashboardStatsData);
        setInsights(smartInsightsData.insights);
      } catch (error) {
        console.error("Failed to fetch data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  useEffect(() => {
    const fetchTransactions = async () => {
      try {
        const transactionsData = await FinPalApi.getTransactions(
          currentPage,
          20,
        );
        setTransactions(transactionsData.transactions);
        setTotalPages(transactionsData.totalPages);
      } catch (error) {
        console.error("Failed to fetch transactions:", error);
      }
    };

    if (currentPage > 1) {
      fetchTransactions();
    }
  }, [currentPage]);

  useEffect(() => {
    const fetchInsights = async () => {
      // const data = await getFinancialInsights(profile);
      // setInsights(data);
    };
    if (profile) {
      fetchInsights();
    }
  }, [profile]);

  useEffect(() => {
    if (activeTab === "transactions") {
      setTransactionsSubTab("analysis");
    }
  }, [activeTab]);

  useEffect(() => {
    if (
      activeTab === "transactions" &&
      transactionsSubTab === "analysis" &&
      spendingAnalysis.observations.length === 0 &&
      spendingAnalysis.optimizations.length === 0 &&
      spendingAnalysis.categories.length === 0 &&
      !analysisLoading
    ) {
      console.log("Fetching spending analysis");
      fetchSpendingAnalysis();
    }
    if (
      activeTab === "expenses" &&
      !expenseAnalysis &&
      !expenseAnalysisLoading
    ) {
      fetchExpenseAnalysis();
    }
  }, [
    activeTab,
    transactionsSubTab,
    expenseAnalysis,
    expenseAnalysisLoading,
    spendingAnalysis,
    analysisLoading,
  ]);

  const fetchSpendingAnalysis = async () => {
    try {
      setAnalysisLoading(true);
      const analysis = await FinPalApi.analyzeSpending();

      console.log("analysis", analysis);
      const transactionCategories = analysis.transactionCategories
        .map((item) => {
          const [rawName, amountStr] = item.split(": ");
          const amount = parseFloat(amountStr.slice(1));
          return {
            name: rawName.replace("_", " "),
            value: Math.abs(amount),
          };
        })
        .sort((a, b) => b.value - a.value);
      setSpendingAnalysis({
        categories: transactionCategories,
        observations: analysis.observations,
        optimizations: analysis.optimizationSuggestions,
      });
    } catch (error) {
      console.error("Failed to fetch spending analysis:", error);
      // setSpendingAnalysis("Unable to load spending analysis at this time.");
      setSpendingAnalysis({
        categories: [],
        observations: [],
        optimizations: [],
      });
    } finally {
      setAnalysisLoading(false);
    }
  };

  const fetchExpenseAnalysis = async () => {
    try {
      setExpenseAnalysisLoading(true);
      const analysis = await FinPalApi.analyzeSpending();
      setExpenseAnalysis(analysis);
    } catch (error) {
      console.error("Failed to fetch expense analysis:", error);
      setExpenseAnalysis(null);
    } finally {
      setExpenseAnalysisLoading(false);
    }
  };

  const submitInvestmentPreferences = async () => {
    const goals = financialGoals.trim();
    if (!goals) {
      setInvestmentFormError("Please enter your financial goals.");
      return;
    }

    try {
      setInvestmentFormError(null);
      setInvestmentAdviceLoading(true);
      const advice = await FinPalApi.getPersonalizedInvestmentAdvice(
        riskTolerance,
        goals,
      );
      setInvestmentAdvice(advice);
    } catch (error) {
      console.error("Failed to fetch personalized investment advice:", error);
      setInvestmentAdvice(null);
      setInvestmentFormError(
        "Unable to generate investment advice right now. Please try again.",
      );
    } finally {
      setInvestmentAdviceLoading(false);
    }
  };

  const handleSendMessage = async () => {
    if (!userInput.trim()) return;
    const msg = userInput;
    setUserInput("");
    setChatMessages((prev) => [...prev, { role: "user", text: msg }]);
    setIsTyping(true);

    try {
      const result = await FinPalApi.queryAgent(msg);
      setChatMessages((prev) => [
        ...prev,
        { role: "ai", text: result.response },
      ]);
    } catch (error) {
      console.error("Failed to get AI response:", error);
      setChatMessages((prev) => [
        ...prev,
        {
          role: "ai",
          text: "Sorry, I encountered an error processing your request. Please try again.",
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#f8fafc] pb-20">
      {loading ? (
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-20">
          <div className="flex items-center justify-center">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
              <p className="text-slate-600">Loading your financial data...</p>
            </div>
          </div>
        </div>
      ) : (
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          {/* Header */}
          <header className="py-6 flex items-center justify-between border-b border-slate-200 mb-6">
            <div className="flex items-center gap-2">
              <div className="bg-indigo-600 p-2 rounded-xl">
                <CircleDollarSign className="text-white" size={24} />
              </div>
              <h1 className="text-2xl font-black text-slate-900 tracking-tight">
                FinPal
              </h1>
            </div>
            <div className="flex items-center gap-4">
              <div className="hidden sm:block text-right">
                <p className="text-sm font-bold text-slate-900">John Doe</p>
              </div>
              <div className="w-10 h-10 rounded-full bg-slate-200 border-2 border-white shadow-sm overflow-hidden">
                <div className="w-full h-full flex items-center justify-center bg-indigo-100 text-indigo-700 font-bold">
                  JD
                </div>
              </div>
            </div>
          </header>

          {/* TOP CHAT INTERFACE */}
          <section className="mb-10">
            <div className="bg-white rounded-3xl shadow-lg border border-slate-200 overflow-hidden flex flex-col h-[400px]">
              <div className="px-6 py-4 bg-slate-50 border-b border-slate-100 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="relative">
                    <div className="w-10 h-10 rounded-full bg-indigo-600 flex items-center justify-center text-white">
                      <MessageSquare size={20} />
                    </div>
                    <div className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-green-500 border-2 border-white rounded-full"></div>
                  </div>
                  <div>
                    <h3 className="font-bold text-slate-800">
                      FinPal Assistant
                    </h3>
                  </div>
                </div>
              </div>

              <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-white">
                {chatMessages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                  >
                    <div
                      className={`max-w-[70%] p-4 rounded-2xl text-sm leading-relaxed ${
                        msg.role === "user"
                          ? "bg-indigo-600 text-white rounded-tr-none shadow-md"
                          : "bg-slate-50 text-slate-800 border border-slate-100 rounded-tl-none"
                      }`}
                      dangerouslySetInnerHTML={{
                        __html: formatMarkdown(msg.text),
                      }}
                    />
                  </div>
                ))}
                {isTyping && (
                  <div className="flex justify-start">
                    <div className="bg-slate-50 p-4 rounded-2xl border border-slate-100 rounded-tl-none">
                      <div className="flex gap-1.5">
                        <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce"></div>
                        <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                        <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                      </div>
                    </div>
                  </div>
                )}
                <div ref={chatEndRef} />
              </div>

              <div className="p-6 bg-slate-50 border-t border-slate-100">
                <div className="flex gap-3 bg-white p-1.5 pl-5 rounded-2xl border border-slate-200 focus-within:border-indigo-500 focus-within:ring-2 focus-within:ring-indigo-100 transition-all shadow-sm">
                  <input
                    type="text"
                    value={userInput}
                    onChange={(e) => setUserInput(e.target.value)}
                    onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
                    placeholder="Ask about your budget, debt strategies, or market trends..."
                    className="flex-1 bg-transparent border-none py-2 text-sm focus:outline-none placeholder:text-slate-400"
                  />
                  <button
                    onClick={handleSendMessage}
                    disabled={!userInput.trim() || isTyping}
                    className="p-3 bg-indigo-600 text-white rounded-xl hover:bg-indigo-700 disabled:opacity-50 disabled:hover:bg-indigo-600 transition-colors shadow-md"
                  >
                    <ChevronRight size={20} />
                  </button>
                </div>
              </div>
            </div>
          </section>

          {/* DASHBOARD STATS OVERVIEW */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <StatCard
              title="Total Cash"
              value={
                dashboardStats
                  ? `$${dashboardStats.totalCash.toLocaleString()}`
                  : "$0"
              }
              icon={Wallet}
              trend={2.4}
              color="indigo"
            />
            <StatCard
              title="Credit Usage"
              value={
                dashboardStats
                  ? `${dashboardStats.creditUsagePercentage.toFixed(1)}%`
                  : "0%"
              }
              icon={CreditCard}
              trend={-1.2}
              color="blue"
            />
            <StatCard
              title="Total Debt"
              value={
                dashboardStats
                  ? `$${dashboardStats.totalDebt.toLocaleString()}`
                  : "$0"
              }
              icon={TrendingDown}
              trend={-2.1}
              color="red"
            />
            <StatCard
              title="Total Investments"
              value={
                dashboardStats
                  ? `$${dashboardStats.totalInvestments.toLocaleString()}`
                  : "$0"
              }
              icon={PiggyBank}
              trend={8.3}
              color="green"
            />
          </div>

          {/* TAB NAVIGATION */}
          <nav className="flex items-center gap-1 bg-slate-200/50 p-1 rounded-2xl mb-8 w-full">
            {[
              { id: "overview", icon: LayoutDashboard, label: "Overview" },
              { id: "transactions", icon: ListOrdered, label: "Transactions" },
              // { id: "expenses", icon: PieChartIcon, label: "Expenses" },
              { id: "investing", icon: PiggyBank, label: "Investing" },
              { id: "markets", icon: Globe, label: "Markets" },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as TabType)}
                className={`flex-1 flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl text-[10px] sm:text-sm font-bold transition-all ${
                  activeTab === tab.id
                    ? "bg-white text-indigo-600 shadow-sm"
                    : "text-slate-500 hover:text-slate-700 hover:bg-slate-200/70"
                }`}
              >
                <tab.icon size={18} className="shrink-0" />
                <span className="inline-block">{tab.label}</span>
              </button>
            ))}
          </nav>

          {/* TAB CONTENT */}
          <div className="transition-all duration-300">
            {activeTab === "overview" && (
              <OverviewTab profile={profile} insights={insights} />
            )}

            {activeTab === "transactions" && (
              <TransactionsTab
                transactionsSubTab={transactionsSubTab}
                setTransactionsSubTab={setTransactionsSubTab}
                analysisLoading={analysisLoading}
                spendingAnalysis={spendingAnalysis}
                colors={COLORS}
                transactions={transactions}
                currentPage={currentPage}
                totalPages={totalPages}
                setCurrentPage={setCurrentPage}
              />
            )}

            {activeTab === "investing" && (
              <InvestingTab
                financialGoals={financialGoals}
                setFinancialGoals={setFinancialGoals}
                riskTolerance={riskTolerance}
                setRiskTolerance={setRiskTolerance}
                submitInvestmentPreferences={submitInvestmentPreferences}
                investmentAdviceLoading={investmentAdviceLoading}
                investmentFormError={investmentFormError}
                investmentAdvice={investmentAdvice}
              />
            )}

            {activeTab === "markets" && (
              <MarketsTab
                marketData={marketData}
                marketAnalysis={marketAnalysis}
              />
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default App;
