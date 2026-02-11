import React from "react";
import { MarketAsset } from "../types";
import {
  ArrowDownRight,
  ArrowUpRight,
  Globe,
  Info,
  Sparkles,
  Target,
  Zap,
} from "lucide-react";

type MarketAnalysis = {
  sentiment: string;
  takeaway: string;
  action: string;
  timestamp?: string | null;
};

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

type MarketsTabProps = {
  marketData: MarketAsset[];
  marketAnalysis: MarketAnalysis | null;
};

export const MarketsTab: React.FC<MarketsTabProps> = ({
  marketData,
  marketAnalysis,
}) => {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-1 gap-8">
      <section className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
        <SectionTitle icon={Globe}>Global Market Pulse</SectionTitle>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {marketData.map((asset) => (
            <div
              key={asset.symbol}
              className="p-6 rounded-3xl bg-slate-50 hover:bg-white hover:shadow-lg transition-all border border-transparent hover:border-slate-100 group"
            >
              <div className="flex justify-between items-start mb-4">
                <span
                  className={`px-2 py-1 rounded-lg font-black text-[10px] tracking-widest ${asset.trend === "up" ? "bg-green-100 text-green-700" : "bg-rose-100 text-rose-700"}`}
                >
                  {asset.symbol}
                </span>
                {asset.trend === "up" ? (
                  <ArrowUpRight className="text-green-500" size={20} />
                ) : (
                  <ArrowDownRight className="text-rose-500" size={20} />
                )}
              </div>
              <h4 className="font-bold text-slate-900 group-hover:text-indigo-600 transition-colors">
                {asset.name}
              </h4>
              <p className="text-2xl font-black text-slate-900 mt-2">
                ${asset.price.toLocaleString()}
              </p>
              <p
                className={`text-xs font-bold mt-1 ${asset.trend === "up" ? "text-green-600" : "text-rose-600"}`}
              >
                {asset.trend === "up" ? "+" : ""}${asset.change.toFixed(2)}
              </p>
            </div>
          ))}
        </div>
        <div className="mt-6 text-center">
          <p className="text-xs text-slate-500">
            Last updated:{" "}
            {marketData.length > 0
              ? new Date(marketData[0].timestamp).toLocaleString()
              : "N/A"}
          </p>
        </div>
      </section>

      <section className="bg-indigo-50 border border-indigo-100 p-8 rounded-[40px] relative overflow-hidden group">
        <div className="absolute top-0 right-0 p-8 opacity-5">
          <Sparkles size={160} />
        </div>
        <div className="flex flex-col md:flex-row gap-10 items-start">
          <div className="md:w-1/3">
            <div className="flex items-center gap-3 mb-4">
              <div className="bg-indigo-600 text-white p-2 rounded-xl">
                <Zap size={20} />
              </div>
              <h3 className="text-lg font-black text-indigo-900 tracking-tight uppercase">
                AI Market Synthesis
              </h3>
            </div>
            {marketAnalysis ? (
              <div className="space-y-2">
                <p className="text-sm font-bold text-slate-500 uppercase tracking-widest">
                  Sentiment
                </p>
                <div
                  className={`text-3xl font-black ${
                    marketAnalysis.sentiment.toLowerCase().includes("bullish")
                      ? "text-green-600"
                      : marketAnalysis.sentiment
                            .toLowerCase()
                            .includes("bearish")
                        ? "text-rose-600"
                        : "text-slate-800"
                  }`}
                >
                  {marketAnalysis.sentiment}
                </div>
              </div>
            ) : (
              <div className="h-20 bg-indigo-200/50 animate-pulse rounded-2xl w-full"></div>
            )}
          </div>

          <div className="md:w-2/3 grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-3xl border border-indigo-100 shadow-sm">
              <div className="flex items-center gap-2 mb-3 text-indigo-600">
                <Info size={16} />
                <h4 className="text-xs font-black uppercase tracking-widest">
                  Key Takeaway
                </h4>
              </div>
              <p className="text-sm text-slate-700 leading-relaxed font-medium">
                {marketAnalysis?.takeaway ||
                  "Analyzing current volatility indices and sector leadership..."}
              </p>
            </div>
            <div className="bg-white p-6 rounded-3xl border border-indigo-100 shadow-sm">
              <div className="flex items-center gap-2 mb-3 text-indigo-600">
                <Target size={16} />
                <h4 className="text-xs font-black uppercase tracking-widest">
                  Strategic Action
                </h4>
              </div>
              <p className="text-sm text-slate-700 leading-relaxed font-medium">
                {marketAnalysis?.action ||
                  "Generating a tactical action aligned to the latest moves..."}
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
