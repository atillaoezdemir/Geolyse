"use client";

import React, { useState } from "react";
import { 
  Plus, 
  Search, 
  TrendingUp, 
  ArrowUpRight,
  Filter,
  BarChart2,
  MoreVertical,
  Activity,
  Zap,
  Target
} from "lucide-react";
import { cn } from "@/lib/utils";
import { motion, AnimatePresence } from "framer-motion";
import { LineChart, Line, ResponsiveContainer } from "recharts";
import { useTranslations } from "next-intl";

const mockTrendData = [
  { v: 10 }, { v: 15 }, { v: 12 }, { v: 18 }, { v: 25 }, { v: 22 }, { v: 30 }
];

const Sparkline = ({ color }: { color: string }) => (
  <div className="h-8 w-20 min-w-[80px]">
    <ResponsiveContainer width="100%" height="100%" minWidth={80} minHeight={32}>
      <LineChart data={mockTrendData}>
        <Line 
          type="monotone" 
          dataKey="v" 
          stroke={color} 
          strokeWidth={2} 
          dot={false} 
          isAnimationActive={true}
        />
      </LineChart>
    </ResponsiveContainer>
  </div>
);

const KeywordRow = ({ kw, i, tKeywords, tCommon }: any) => (
  <motion.tr 
    initial={{ opacity: 0, x: -20 }}
    animate={{ opacity: 1, x: 0 }}
    transition={{ duration: 0.3, delay: i * 0.05 }}
    className="group border-b border-border/50 hover:bg-muted/30 transition-all cursor-pointer relative"
  >
    <td className="px-8 py-6">
      <div className="flex items-center gap-4">
        <div className="size-10 rounded-xl bg-primary/10 flex items-center justify-center text-primary group-hover:scale-110 transition-transform">
          <Target size={18} />
        </div>
        <div>
          <p className="text-sm font-black text-foreground group-hover:text-primary transition-colors leading-tight">
            {kw.text}
          </p>
          <div className="flex items-center gap-2 mt-1">
            <div className="size-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">Live Tracking</span>
          </div>
        </div>
      </div>
    </td>
    <td className="px-8 py-6">
      <div className="flex flex-col">
        <span className="text-sm font-black text-foreground">{kw.volume}</span>
        <span className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">Monthly MSV</span>
      </div>
    </td>
    <td className="px-8 py-6">
      <span className={cn(
        "px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-[0.1em] border shadow-sm",
        kw.intent === 'Commercial' ? "bg-amber-500/10 border-amber-500/20 text-amber-500" :
        kw.intent === 'Transactional' ? "bg-primary/10 border-primary/20 text-primary" :
        "bg-indigo-500/10 border-indigo-500/20 text-indigo-500"
      )}>
        {tKeywords(`intent_${kw.intent.toLowerCase()}` as any)}
      </span>
    </td>
    <td className="px-8 py-6">
      <div className="flex items-center gap-4">
        <div className="flex flex-col">
          <span className="text-[10px] font-black text-primary uppercase flex items-center gap-1 mb-1">
            <TrendingUp size={10} /> {kw.trend}
          </span>
          <Sparkline color={kw.trend.startsWith('+') ? "var(--primary)" : "#ef4444"} />
        </div>
      </div>
    </td>
    <td className="px-8 py-6">
      <div className="flex flex-col items-center">
        <div className="text-[10px] font-black text-foreground mb-1">{kw.impact}%</div>
        <div className="w-16 h-1.5 bg-muted rounded-full overflow-hidden">
          <motion.div 
            initial={{ width: 0 }}
            animate={{ width: `${kw.impact}%` }}
            transition={{ duration: 1, delay: i * 0.1 }}
            className="h-full bg-primary"
          />
        </div>
      </div>
    </td>
    <td className="px-8 py-6 text-right">
      <div className="flex items-center justify-end gap-2 opacity-0 group-hover:opacity-100 transition-all translate-x-2 group-hover:translate-x-0">
        <button className="size-9 rounded-lg bg-card border border-border flex items-center justify-center text-muted-foreground hover:text-primary hover:border-primary/30 transition-all">
          <BarChart2 size={16} />
        </button>
        <button className="size-9 rounded-lg bg-primary text-primary-foreground flex items-center justify-center shadow-lg shadow-primary/20">
          <ArrowUpRight size={18} />
        </button>
      </div>
      <div className="group-hover:hidden">
        <MoreVertical size={18} className="text-muted-foreground ml-auto" />
      </div>
    </td>
  </motion.tr>
);

export default function KeywordsPage() {
  const tKeywords = useTranslations("keywords");
  const tCommon = useTranslations("common");
  const [searchQuery, setSearchQuery] = useState("");

  const keywords = [
    { text: "best e-commerce platform 2026", volume: "12.4k", trend: "+12%", intent: "Commercial", impact: 92 },
    { text: "shopify vs custom build", volume: "8.2k", trend: "+5%", intent: "Informational", impact: 78 },
    { text: "headless commerce solutions", volume: "4.1k", trend: "+24%", intent: "Transactional", impact: 85 },
    { text: "how to scale online store", volume: "15.9k", trend: "-2%", intent: "Informational", impact: 64 },
    { text: "fastest checkout experience", volume: "2.5k", trend: "+45%", intent: "Commercial", impact: 96 },
  ];

  return (
    <div className="space-y-8 pb-12">
      {/* Background Mesh Effect */}
      <div className="fixed inset-0 pointer-events-none -z-10 overflow-hidden opacity-30">
        <div className="absolute top-[10%] left-[20%] w-[30%] h-[30%] rounded-full bg-primary/10 blur-[100px]" />
        <div className="absolute bottom-[20%] right-[10%] w-[40%] h-[40%] rounded-full bg-indigo-500/10 blur-[120px]" />
      </div>

      <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
        <div>
          <h1 className="text-4xl font-black text-foreground uppercase tracking-tight">{tKeywords("title")}</h1>
          <p className="text-sm font-bold text-muted-foreground uppercase tracking-widest mt-1">{tKeywords("subtitle")}</p>
        </div>
        
        <div className="flex flex-col sm:flex-row gap-4 w-full lg:w-auto">
          <div className="relative flex-1 sm:min-w-[400px] group">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={18} />
            <input 
              type="text" 
              placeholder={tKeywords("search_placeholder")}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full h-14 bg-card/50 backdrop-blur-xl border border-border rounded-2xl pl-12 pr-4 text-sm font-bold focus:ring-2 focus:ring-primary/10 focus:border-primary outline-none transition-all"
            />
          </div>
          <div className="flex gap-2">
            <button className="h-14 px-6 flex items-center gap-2 bg-card/50 backdrop-blur-xl border border-border rounded-2xl text-xs font-black uppercase tracking-widest hover:bg-muted transition-all">
              <Filter size={16} />
              {tCommon("filters")}
            </button>
            <button className="h-14 px-8 flex items-center gap-2 bg-primary text-primary-foreground rounded-2xl text-xs font-black uppercase tracking-[0.15em] hover:opacity-90 transition-all shadow-2xl shadow-primary/30">
              <Plus size={20} />
              {tKeywords("add_keyword")}
            </button>
          </div>
        </div>
      </div>

      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="bg-card/50 backdrop-blur-xl border border-border/50 rounded-[3rem] overflow-hidden"
      >
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-border/50">
                <th className="px-8 py-6 text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em]">{tKeywords("table_header_keyword")}</th>
                <th className="px-8 py-6 text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em]">{tKeywords("table_header_volume")}</th>
                <th className="px-8 py-6 text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em]">{tKeywords("table_header_intent")}</th>
                <th className="px-8 py-6 text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em]">{tKeywords("table_header_trend")}</th>
                <th className="px-8 py-6 text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em] text-center">{tKeywords("table_header_impact")}</th>
                <th className="px-8 py-6 text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em] text-right">{tCommon("actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/30">
              {keywords.map((kw, i) => (
                <KeywordRow key={i} kw={kw} i={i} tKeywords={tKeywords} tCommon={tCommon} />
              ))}
            </tbody>
          </table>
        </div>
        
        <div className="p-8 bg-muted/20 flex flex-col sm:flex-row justify-between items-center gap-6">
          <div className="flex items-center gap-4">
            <div className="size-10 rounded-xl bg-amber-500/10 flex items-center justify-center text-amber-500">
              <Zap size={20} />
            </div>
            <p className="text-xs font-bold text-muted-foreground max-w-sm">
              <span className="text-foreground font-black">AI Insight:</span> Moving "headless commerce" to page 1 could increase organic revenue by <span className="text-primary font-black">18.5%</span>.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <div className="text-[10px] font-black text-muted-foreground uppercase tracking-widest">Showing 5 of 156 Keywords</div>
            <div className="flex gap-1 ml-4">
              <button className="size-8 rounded-lg bg-card border border-border flex items-center justify-center text-muted-foreground hover:text-primary transition-all">1</button>
              <button className="size-8 rounded-lg hover:bg-card flex items-center justify-center text-muted-foreground">2</button>
              <button className="size-8 rounded-lg hover:bg-card flex items-center justify-center text-muted-foreground">3</button>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
