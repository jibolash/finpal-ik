import React from "react";
import { Transaction } from "../types";
import {
  TrendingUp,
  Banknote,
  PieChart as PieChartIcon,
  Info,
  Activity,
  Lightbulb,
  CheckCircle2,
  ArrowUpRight,
  ArrowDownRight,
  AlertCircle,
} from "lucide-react";

type TransactionsSubTab = "analysis" | "history";

type IconComponent = React.ComponentType<{
  size?: string | number;
  className?: string;
}>;

type SectionTitleProps = {
  children: React.ReactNode;
  icon?: IconComponent;
};

const SectionTitle = ({ children, icon: Icon }: SectionTitleProps) => (
  <h2 className="text-xl font-bold text-slate-800 flex items-center gap-2 mb-6">
    {Icon && <Icon className="text-indigo-600" size={24} />}
    {children}
  </h2>
);

type SpendingAnalysis = {
  categories: Array<{ name: string; value: number }>;
  observations: string[];
  optimizations: string[];
};

type TransactionsTabProps = {
  transactionsSubTab: TransactionsSubTab;
  setTransactionsSubTab: (tab: TransactionsSubTab) => void;
  analysisLoading: boolean;
  spendingAnalysis: SpendingAnalysis;
  colors: string[];
  transactions: Transaction[];
  currentPage: number;
  totalPages: number;
  setCurrentPage: (page: number) => void;
};

export const TransactionsTab: React.FC<TransactionsTabProps> = ({
  transactionsSubTab,
  setTransactionsSubTab,
  analysisLoading,
  spendingAnalysis,
  colors,
  transactions,
  currentPage,
  totalPages,
  setCurrentPage,
}) => {
  return (
    <div className="space-y-8">
      <div className="flex justify-center">
        <nav className="flex items-center gap-1 bg-slate-200/50 p-1 rounded-2xl w-fit">
          <button
            onClick={() => setTransactionsSubTab("analysis")}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-bold transition-all ${
              transactionsSubTab === "analysis"
                ? "bg-white text-indigo-600 shadow-sm"
                : "text-slate-500 hover:text-slate-700 hover:bg-slate-200/70"
            }`}
          >
            <TrendingUp size={18} />
            <span className="hidden sm:inline">AI Analysis</span>
          </button>
          <button
            onClick={() => setTransactionsSubTab("history")}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-bold transition-all ${
              transactionsSubTab === "history"
                ? "bg-white text-indigo-600 shadow-sm"
                : "text-slate-500 hover:text-slate-700 hover:bg-slate-200/70"
            }`}
          >
            <Banknote size={18} />
            <span className="hidden sm:inline">History</span>
          </button>
        </nav>
      </div>

      {transactionsSubTab === "analysis" && (
        <section className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
          <SectionTitle icon={TrendingUp}>
            AI Spending Analysis & Recommendations
          </SectionTitle>
          {analysisLoading ? (
            <div className="space-y-4">
              {[1, 2, 3].map((i) => (
                <div
                  key={i}
                  className="h-4 bg-slate-200 animate-pulse rounded"
                ></div>
              ))}
            </div>
          ) : (
            <div className="prose prose-slate max-w-none">
              <div className="whitespace-pre-wrap text-slate-700 leading-relaxed">
                {spendingAnalysis.observations.length > 0 &&
                spendingAnalysis.optimizations.length > 0 ? (
                  <div className="lg:col-span-7 grid grid-cols-1 md:grid-cols-2 gap-8">
                    <div className="lg:col-span-5 border-r border-slate-100 pr-0 lg:pr-8">
                      <h3 className="text-xs font-black text-slate-400 uppercase tracking-widest mb-6 flex items-center gap-2">
                        <PieChartIcon size={14} /> Spending by Category
                      </h3>
                      <div className="space-y-6">
                        {spendingAnalysis.categories.map((cat, idx) => (
                          <div key={idx} className="space-y-2">
                            <div className="flex justify-between text-xs font-bold">
                              <span className="text-slate-700 capitalize">
                                {cat.name}
                              </span>
                              <span className="text-indigo-600">
                                ${cat.value.toLocaleString()}
                              </span>
                            </div>
                            <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
                              <div
                                className="h-full rounded-full transition-all duration-1000"
                                style={{
                                  width: `${
                                    (cat.value /
                                      spendingAnalysis.categories[0].value) *
                                    100
                                  }%`,
                                  backgroundColor: colors[idx % colors.length],
                                }}
                              ></div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                    <div className="space-y-4">
                      <h3 className="text-xs font-black text-amber-600 bg-amber-50 px-3 py-1.5 rounded-lg inline-flex items-center gap-2 uppercase tracking-widest mb-2">
                        <Info size={14} /> Key Observations
                      </h3>
                      <div className="space-y-3">
                        {spendingAnalysis.observations.map((obs, idx) => (
                          <div
                            key={idx}
                            className="flex gap-3 items-start group"
                          >
                            <div className="mt-1 text-slate-300 group-hover:text-amber-400 transition-colors">
                              <Activity size={16} />
                            </div>
                            <p className="text-sm text-slate-600 font-medium leading-relaxed">
                              {obs}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="space-y-4">
                      <h3 className="text-xs font-black text-emerald-600 bg-emerald-50 px-3 py-1.5 rounded-lg inline-flex items-center gap-2 uppercase tracking-widest mb-2">
                        <Lightbulb size={14} /> 5 Optimization Suggestions
                      </h3>
                      <div className="space-y-3">
                        {spendingAnalysis.optimizations.map((sug, idx) => (
                          <div
                            key={idx}
                            className="flex gap-3 items-start group"
                          >
                            <div className="mt-1 text-slate-300 group-hover:text-emerald-500 transition-colors">
                              <CheckCircle2 size={16} />
                            </div>
                            <p className="text-sm text-slate-600 font-semibold leading-relaxed">
                              {sug}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  "Loading analysis..."
                )}
              </div>
            </div>
          )}
        </section>
      )}

      {transactionsSubTab === "history" && (
        <section className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
          <div className="flex justify-between items-center mb-8">
            <SectionTitle icon={Banknote}>Transaction History</SectionTitle>
          </div>

          <div className="flex justify-between items-center mb-6">
            <div className="text-sm text-slate-500">
              Showing page {currentPage} of {totalPages}
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                disabled={currentPage === 1}
                className="px-3 py-1 bg-slate-100 text-slate-600 rounded-lg text-sm font-medium hover:bg-slate-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Previous
              </button>
              <button
                onClick={() =>
                  setCurrentPage(Math.min(totalPages, currentPage + 1))
                }
                disabled={currentPage === totalPages}
                className="px-3 py-1 bg-slate-100 text-slate-600 rounded-lg text-sm font-medium hover:bg-slate-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Next
              </button>
            </div>
          </div>

          <div className="space-y-4">
            {transactions.map((t) => (
              <div
                key={t.id}
                className={`flex items-center justify-between p-5 rounded-3xl border transition-all ${
                  t.isAnomaly
                    ? "bg-rose-50/50 border-rose-100"
                    : "bg-white border-slate-50 hover:border-slate-200"
                }`}
              >
                <div className="flex items-center gap-5">
                  <div
                    className={`w-12 h-12 rounded-2xl flex items-center justify-center ${
                      t.amount > 0
                        ? "bg-green-100 text-green-600"
                        : "bg-slate-100 text-slate-500"
                    }`}
                  >
                    {t.category === "income" ? (
                      <ArrowUpRight size={24} />
                    ) : (
                      <ArrowDownRight size={24} />
                    )}
                  </div>
                  <div>
                    <p className="font-bold text-slate-900 text-base">
                      {t.description}
                    </p>
                    <div className="flex items-center gap-3 mt-1">
                      <span className="text-xs font-medium text-slate-400">
                        {t.date}
                      </span>
                      <span className="text-[10px] px-2 py-0.5 rounded-lg bg-slate-100 text-slate-500 font-bold uppercase tracking-tight">
                        {t.category.replace("_", " ")}
                      </span>
                      {t.isAnomaly && (
                        <span className="flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-lg bg-rose-200 text-rose-800 font-bold uppercase tracking-tight">
                          <AlertCircle size={12} /> Outlier Detected
                        </span>
                      )}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <p
                    className={`text-lg font-black ${
                      t.amount > 0 ? "text-green-600" : "text-slate-900"
                    }`}
                  >
                    {t.amount > 0 ? "+" : ""}$
                    {Math.abs(t.amount).toLocaleString()}
                  </p>
                  <div className="mt-1 flex items-center justify-end gap-1.5">
                    <div className="w-24 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-indigo-500 rounded-full"
                        style={{ width: `${t.confidence * 100}%` }}
                      ></div>
                    </div>
                    <p className="text-[10px] text-slate-400 font-bold">
                      {Math.round(t.confidence * 100)}%
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
