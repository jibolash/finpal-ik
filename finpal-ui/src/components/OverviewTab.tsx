import React from "react";
import type { FinancialProfile } from "../types";
import { AlertCircle, Landmark, ShieldCheck, Wallet } from "lucide-react";

type IconComponent = React.ComponentType<{
  size?: string | number;
  className?: string;
}>;

type InsightImpact = "high" | "medium" | "low";

type OverviewInsight = {
  title: string;
  description: string;
  impact: InsightImpact;
};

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

type OverviewTabProps = {
  profile: FinancialProfile | null;
  insights: OverviewInsight[];
  accountsLimit?: number;
};

export const OverviewTab: React.FC<OverviewTabProps> = ({
  profile,
  insights,
  accountsLimit = 4,
}) => {
  return (
    <div className="grid grid-cols-1 gap-8">
      <div className="space-y-8">
        <div className="space-y-6">
          <SectionTitle icon={Wallet}>Connected Accounts</SectionTitle>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {profile?.accounts.slice(0, accountsLimit).map((acc) => (
              <div
                key={acc.id}
                className="group p-6 bg-white border border-slate-100 rounded-3xl flex justify-between items-center shadow-sm hover:shadow-md hover:border-indigo-100 transition-all"
              >
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-slate-50 rounded-lg text-slate-400 group-hover:bg-indigo-600 group-hover:text-white transition-colors">
                    <Landmark size={16} />
                  </div>
                  <div>
                    <p className="text-[10px] text-slate-400 uppercase font-black tracking-widest">
                      {acc.institution}
                    </p>
                    <p className="text-sm font-bold text-slate-800 mt-1">
                      {acc.name}
                    </p>
                  </div>
                </div>
                <p className="text-lg font-black text-indigo-600">
                  ${acc.balance.toLocaleString()}
                </p>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-6">
          <SectionTitle icon={ShieldCheck}>Smart Insights</SectionTitle>
          {insights.length > 0 ? (
            insights.map((insight, idx) => (
              <div
                key={idx}
                className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm hover:shadow-md transition-all group"
              >
                <div className="flex items-start gap-4">
                  <div className="p-3 rounded-2xl bg-indigo-50 text-indigo-600 group-hover:bg-indigo-600 group-hover:text-white transition-colors">
                    <AlertCircle size={16} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-3 w-full">
                      <h4 className="font-bold text-slate-900 leading-tight flex-1 min-w-0">
                        {insight.title}
                      </h4>
                      <span
                        className={`shrink-0 text-[10px] px-2.5 py-1 rounded-full font-black uppercase tracking-tighter ${
                          insight.impact === "high"
                            ? "bg-rose-50 text-rose-600"
                            : insight.impact === "medium"
                              ? "bg-amber-50 text-amber-600"
                              : "bg-emerald-50 text-emerald-600"
                        }`}
                      >
                        {insight.impact} Priority
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 mt-2 leading-relaxed">
                      {insight.description}
                    </p>
                  </div>
                </div>
              </div>
            ))
          ) : (
            <div className="space-y-4">
              {[1, 2, 3].map((i) => (
                <div
                  key={i}
                  className="h-32 bg-slate-200 animate-pulse rounded-3xl"
                ></div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
