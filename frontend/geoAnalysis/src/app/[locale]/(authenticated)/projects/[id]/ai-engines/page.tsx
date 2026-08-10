"use client";

import React from "react";
import { 
  Bot, 
  MessageSquare, 
  Search, 
  Zap,
  CheckCircle2,
  TrendingUp,
  Globe,
  Users,
  FileText,
  Share2,
  Sparkles,
  ArrowUpRight
} from "lucide-react";
import { cn } from "@/lib/utils";
import { motion } from "framer-motion";
import { AreaChart, Area, ResponsiveContainer, XAxis, YAxis, Tooltip } from "recharts";
import { useTranslations } from "next-intl";

const mockTrendData = [
  { name: 'W1', value: 40 },
  { name: 'W2', value: 35 },
  { name: 'W3', value: 55 },
  { name: 'W4', value: 75 },
  { name: 'W5', value: 65 },
  { name: 'W6', value: 85 },
];

const EngineCard = ({ name, icon: Icon, visibility, color, i, tAi }: any) => (
  <motion.div 
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.5, delay: i * 0.1 }}
    className="bg-card/50 backdrop-blur-xl border border-border/50 rounded-[2.5rem] p-8 space-y-6 relative overflow-hidden group hover:border-primary/50 transition-all duration-500 shadow-xl hover:shadow-primary/5"
  >
    {/* Mesh Background */}
    <div className={cn("absolute top-0 right-0 w-48 h-48 -mr-24 -mt-24 blur-[80px] opacity-20 transition-all group-hover:opacity-40", color)} />
    
    <div className="flex justify-between items-start relative z-10">
      <div className="flex items-center gap-4">
        <div className={cn("size-14 rounded-2xl flex items-center justify-center text-white shadow-2xl transition-transform group-hover:scale-110", color)}>
          <Icon size={28} />
        </div>
        <div>
          <h3 className="text-xl font-black text-foreground uppercase tracking-tight">{name}</h3>
          <span className="text-[10px] font-black text-muted-foreground uppercase tracking-widest">{tAi("visibility_rate")}</span>
        </div>
      </div>
      <div className="flex flex-col items-end">
        <div className="flex items-center gap-1 text-emerald-500 text-[10px] font-black uppercase tracking-widest bg-emerald-500/10 px-2 py-1 rounded-lg">
          <TrendingUp size={12} /> +4.2%
        </div>
      </div>
    </div>

    <div className="space-y-4 relative z-10">
      <div className="flex justify-between items-end">
        <span className="text-6xl font-black text-foreground tracking-tighter">{visibility}%</span>
        <div className="w-32 h-12">
          <ResponsiveContainer width="100%" height="100%" minWidth={0} minHeight={0}>
            <AreaChart data={mockTrendData}>
              <defs>
                <linearGradient id={`grad-${i}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={color.replace('bg-', '')} stopOpacity={0.3}/>
                  <stop offset="95%" stopColor={color.replace('bg-', '')} stopOpacity={0}/>
                </linearGradient>
              </defs>
              <Area 
                type="monotone" 
                dataKey="value" 
                stroke={color.replace('bg-', '')} 
                fillOpacity={1} 
                fill={`url(#grad-${i})`} 
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
      
      <div className="space-y-2">
        <div className="h-2 w-full bg-muted rounded-full overflow-hidden">
          <motion.div 
            initial={{ width: 0 }}
            animate={{ width: `${visibility}%` }}
            transition={{ duration: 1, delay: i * 0.2 }}
            className={cn("h-full rounded-full", color)} 
          />
        </div>
        <div className="flex justify-between text-[9px] font-black text-muted-foreground uppercase tracking-widest">
          <span>{tAi("mentions_trend")}</span>
          <span className="text-foreground">Optimal Citation</span>
        </div>
      </div>
    </div>

    <div className="flex items-center gap-3 pt-2 relative z-10">
      <div className="size-6 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
        <CheckCircle2 size={14} />
      </div>
      <span className="text-xs font-bold text-muted-foreground">{tAi("citation_frequency")}</span>
    </div>
  </motion.div>
);

export default function AiEnginesPage() {
  const tAi = useTranslations("ai_engines");
  const tCommon = useTranslations("common");

  const engines = [
    { name: "ChatGPT", icon: MessageSquare, visibility: 85, color: "bg-[#10a37f]" },
    { name: "Claude", icon: Bot, visibility: 72, color: "bg-[#d97757]" },
    { name: "Gemini", icon: Zap, visibility: 64, color: "bg-[#4285f4]" },
    { name: "Perplexity", icon: Search, visibility: 91, color: "bg-[#20b2aa]" },
  ];

  return (
    <div className="space-y-8 pb-12 relative">
      {/* Background Mesh */}
      <div className="fixed inset-0 pointer-events-none -z-10 overflow-hidden opacity-20">
        <div className="absolute top-[20%] right-[10%] w-[40%] h-[40%] rounded-full bg-emerald-500/10 blur-[120px]" />
        <div className="absolute bottom-[10%] left-[20%] w-[30%] h-[30%] rounded-full bg-blue-500/10 blur-[100px]" />
      </div>

      <div>
        <h1 className="text-4xl font-black text-foreground uppercase tracking-tight">{tAi("title")}</h1>
        <p className="text-sm font-bold text-muted-foreground uppercase tracking-widest mt-1">{tAi("subtitle")}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {engines.map((e, i) => (
          <EngineCard key={i} {...e} i={i} tAi={tAi} />
        ))}
      </div>

      <div className="bg-card/50 backdrop-blur-xl border border-border/50 rounded-[3rem] p-10 overflow-hidden relative shadow-2xl">
        <div className="absolute top-0 right-0 w-96 h-96 bg-primary/5 blur-[100px] -mr-48 -mt-48" />
        
        <div className="relative z-10 space-y-10">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
            <div>
              <h2 className="text-2xl font-black text-foreground uppercase tracking-tight">{tAi("sources_title")}</h2>
              <p className="text-sm font-bold text-muted-foreground uppercase tracking-widest mt-1">{tAi("sources_subtitle")}</p>
            </div>
            <button className="px-6 py-3 bg-muted border border-border rounded-2xl text-[10px] font-black uppercase tracking-widest hover:bg-sidebar-accent transition-all flex items-center gap-2">
              <Globe size={14} /> View All Sources
            </button>
          </div>
          
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
            <div className="lg:col-span-2 space-y-6">
              {[
                { name: "Documentation", count: "4.2k", percent: 85, icon: FileText, color: "text-blue-500" },
                { name: "Community Forums", count: "1.8k", percent: 62, icon: Users, color: "text-emerald-500" },
                { name: "Tech Blogs", count: "950", percent: 45, icon: Share2, color: "text-amber-500" },
                { name: "Social Media", count: "1.2k", percent: 55, icon: Globe, color: "text-indigo-500" },
              ].map((source, i) => (
                <motion.div 
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.5 + i * 0.1 }}
                  key={i} 
                  className="group cursor-pointer"
                >
                  <div className="flex items-center gap-6 mb-2">
                    <div className={cn("size-8 rounded-lg bg-muted flex items-center justify-center group-hover:bg-primary/10 group-hover:text-primary transition-all", source.color)}>
                      <source.icon size={16} />
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between items-end mb-1">
                        <span className="text-xs font-black text-foreground uppercase tracking-widest">{source.name}</span>
                        <span className="text-[10px] font-black text-primary uppercase tracking-widest">{source.count} Mentions</span>
                      </div>
                      <div className="h-1.5 w-full bg-muted rounded-full overflow-hidden">
                        <motion.div 
                          initial={{ width: 0 }}
                          animate={{ width: `${source.percent}%` }}
                          transition={{ duration: 1, delay: 0.8 + i * 0.1 }}
                          className="h-full bg-primary rounded-full" 
                        />
                      </div>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
            
            <motion.div 
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.8 }}
              className="bg-gradient-to-br from-primary/10 to-transparent rounded-[2.5rem] p-10 border border-primary/20 flex flex-col items-center justify-center text-center space-y-6 relative overflow-hidden group shadow-inner"
            >
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(61,154,139,0.1),transparent)] group-hover:scale-150 transition-transform duration-1000" />
              <div className="size-20 rounded-3xl bg-primary text-primary-foreground flex items-center justify-center shadow-2xl shadow-primary/40 relative z-10 animate-pulse">
                <Sparkles size={40} />
              </div>
              <div className="space-y-2 relative z-10">
                <h3 className="text-xl font-black text-foreground uppercase tracking-widest">{tAi("perception_title")}</h3>
                <p className="text-xs font-bold text-muted-foreground uppercase tracking-widest leading-relaxed">
                  {tAi("perception_desc")}
                </p>
                <div className="mt-4 px-4 py-2 bg-primary/20 border border-primary/30 rounded-xl">
                  <span className="text-primary font-black italic text-sm tracking-tight">{tAi("perception_tag")}</span>
                </div>
              </div>
              <button className="mt-4 flex items-center gap-2 text-[10px] font-black text-primary uppercase tracking-[0.2em] group/btn relative z-10">
                Deep Analysis <ArrowUpRight size={14} className="group-hover/btn:translate-x-1 group-hover/btn:-translate-y-1 transition-transform" />
              </button>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
}
