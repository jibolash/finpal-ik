import React from "react";
import { AlertCircle, ShieldCheck, Target } from "lucide-react";

type RiskTolerance = "conservative" | "moderate" | "aggressive";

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

type InvestmentAdvice = {
  investmentStrategy: string;
  concreteSteps: string[];
  assumptions: string;
};

type InvestingTabProps = {
  financialGoals: string;
  setFinancialGoals: (goals: string) => void;
  riskTolerance: RiskTolerance;
  setRiskTolerance: (risk: RiskTolerance) => void;
  submitInvestmentPreferences: () => void;
  investmentAdviceLoading: boolean;
  investmentFormError: string | null;
  investmentAdvice: InvestmentAdvice | null;
};

export const InvestingTab: React.FC<InvestingTabProps> = ({
  financialGoals,
  setFinancialGoals,
  riskTolerance,
  setRiskTolerance,
  submitInvestmentPreferences,
  investmentAdviceLoading,
  investmentFormError,
  investmentAdvice,
}) => {
  return (
    <div className="space-y-8">
      <section className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
        <SectionTitle icon={Target}>
          Personalize your investment plan
        </SectionTitle>

        <div className="grid grid-cols-1 gap-6">
          <div>
            <label className="block text-xs font-black text-slate-500 uppercase tracking-widest mb-2">
              Financial goals
            </label>
            <textarea
              value={financialGoals}
              onChange={(e) => setFinancialGoals(e.target.value)}
              rows={3}
              placeholder='Example: "Build a 6-month emergency fund, invest for retirement, and save for a home down payment in 3 years."'
              className="w-full px-4 py-3 rounded-2xl border border-slate-200 bg-white text-slate-800 font-medium focus:outline-none focus:ring-2 focus:ring-indigo-100 focus:border-indigo-300 resize-none"
            />
          </div>

          <div>
            <label className="block text-xs font-black text-slate-500 uppercase tracking-widest mb-2">
              Risk tolerance
            </label>
            <select
              value={riskTolerance}
              onChange={(e) =>
                setRiskTolerance(e.target.value as RiskTolerance)
              }
              className="w-full px-4 py-3 rounded-2xl border border-slate-200 bg-white text-slate-800 font-semibold focus:outline-none focus:ring-2 focus:ring-indigo-100 focus:border-indigo-300 appearance-none bg-none"
            >
              <option value="conservative">Conservative</option>
              <option value="moderate">Moderate</option>
              <option value="aggressive">Aggressive</option>
            </select>
          </div>
        </div>

        <div className="mt-4 flex flex-col items-center justify-between gap-3">
          <button
            onClick={submitInvestmentPreferences}
            disabled={investmentAdviceLoading}
            className="inline-flex items-center justify-center px-5 py-3 rounded-2xl bg-indigo-600 text-white font-black hover:bg-indigo-700 disabled:opacity-50 disabled:hover:bg-indigo-600 transition-colors"
          >
            {investmentAdviceLoading
              ? "Generating..."
              : "Generate Investment Plan"}
          </button>
          {investmentFormError && (
            <p className="text-sm font-semibold text-rose-600">
              {investmentFormError}
            </p>
          )}
        </div>
      </section>

      {(investmentAdviceLoading || investmentAdvice) && (
        <section className="bg-indigo-50 border border-indigo-100 p-8 rounded-[40px] overflow-hidden relative group">
          <div className="absolute top-0 right-0 p-12 opacity-5 pointer-events-none">
            <Target size={300} strokeWidth={1} />
          </div>
          <div className="relative z-10">
            <SectionTitle icon={ShieldCheck}>
              <span className="text-indigo-900">AI Investment Strategy</span>
            </SectionTitle>
            {investmentAdviceLoading ? (
              <div className="space-y-4">
                <div className="h-4 bg-indigo-200/50 animate-pulse rounded"></div>
                <div className="h-4 bg-indigo-200/50 animate-pulse rounded w-3/4"></div>
                <div className="h-4 bg-indigo-200/50 animate-pulse rounded w-1/2"></div>
              </div>
            ) : investmentAdvice ? (
              <div className="prose prose-slate max-w-none">
                <div className="whitespace-pre-line text-slate-700 leading-relaxed mb-8">
                  {investmentAdvice.investmentStrategy}
                </div>
              </div>
            ) : null}
          </div>

          {investmentAdvice && (
            <div className="grid grid-cols-1 gap-8">
              <section className="bg-white p-8 rounded-3xl shadow-sm border border-indigo-100">
                <SectionTitle icon={Target}>Concrete Steps</SectionTitle>
                <div className="space-y-4">
                  {investmentAdvice.concreteSteps.map((step, index) => (
                    <div
                      key={index}
                      className="flex items-start gap-4 p-4 bg-slate-50 rounded-2xl border border-slate-100 hover:bg-slate-100 transition-colors"
                    >
                      <div className="flex-shrink-0 w-8 h-8 bg-indigo-600 text-white rounded-full flex items-center justify-center font-bold text-sm">
                        {index + 1}
                      </div>
                      <div className="flex-1">
                        <p className="text-slate-700 leading-relaxed">{step}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              <section className="bg-white p-8 rounded-3xl shadow-sm border border-indigo-100">
                <SectionTitle icon={AlertCircle}>Key Assumptions</SectionTitle>
                <div className="prose prose-slate max-w-none">
                  <div className="whitespace-pre-line text-slate-700 leading-relaxed">
                    {investmentAdvice.assumptions}
                  </div>
                </div>
              </section>
            </div>
          )}
        </section>
      )}
    </div>
  );
};
