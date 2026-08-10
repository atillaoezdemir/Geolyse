"use client";

import React from "react";
import { 
  Navigation, 
  Layers,
  Globe,
  TrendingUp,
  MapPin,
  Languages,
  Zap,
  ArrowUpRight,
  MousePointer2
} from "lucide-react";
import { cn } from "@/lib/utils";
import { motion } from "framer-motion";
import RotatingEarth from "@/components/ui/wireframe-dotted-globe";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from "recharts";
import { useTranslations } from "next-intl";

const languageData = [
  { name: 'English', value: 65, color: '#3D9A8B' },
  { name: 'Turkish', value: 15, color: '#63C2D2' },
  { name: 'German', value: 12, color: '#0F766E' },
  { name: 'Others', value: 8, color: '#94A3B8' },
];

type Region = {
  name: string;
  score: number;
  color: string;
  borderClass: string;
};

type RegionCardProps = {
  region: Region;
  i: number;
  tGeo: ReturnType<typeof useTranslations>;
};

const RegionCard = ({ region, i, tGeo }: RegionCardProps) => {
  const visibilityLabel =
    region.score > 80 ? "high_visibility" : region.score > 50 ? "medium_visibility" : "low_visibility";

  return (
  <motion.div 
    initial={{ opacity: 0, x: 20 }}
    animate={{ opacity: 1, x: 0 }}
    transition={{ duration: 0.5, delay: i * 0.1 }}
    className={cn(
      "group bg-card/40 backdrop-blur-xl border border-border/50 rounded-2xl p-4 transition-all cursor-pointer shadow-lg",
      region.borderClass
    )}
  >
    <div className="flex justify-between items-start mb-3">
        <div className="flex items-center gap-3">
        <div
          className="size-8 rounded-lg flex items-center justify-center group-hover:scale-110 transition-transform"
          style={{ backgroundColor: `${region.color}1A`, color: region.color }}
        >
          <MapPin size={16} />
        </div>
        <span
          className="text-sm font-black transition-colors whitespace-nowrap overflow-hidden text-ellipsis"
          style={{ color: region.color }}
        >
          {region.name}
        </span>
      </div>
      <div
        className="flex items-center gap-1 text-[10px] font-black uppercase tracking-widest shrink-0"
        style={{ color: region.color }}
      >
        <TrendingUp size={10} /> +2.4%
      </div>
    </div>
    
    <div className="space-y-2">
      <div className="flex justify-between text-[10px] font-black text-muted-foreground uppercase tracking-widest">
        <span className="truncate pr-2">{tGeo(visibilityLabel)}</span>
        <span className="text-foreground">{region.score}%</span>
      </div>
      <div className="h-1.5 w-full bg-muted rounded-full overflow-hidden">
        <motion.div 
          initial={{ width: 0 }}
          animate={{ width: `${region.score}%` }}
          transition={{ duration: 1, delay: 0.5 + i * 0.1 }}
          className="h-full rounded-full"
          style={{ backgroundColor: region.color }}
        />
      </div>
    </div>
  </motion.div>
  );
};

export default function GeoInsightsPage() {
  const tGeo = useTranslations("geo_insights");
  const tCommon = useTranslations("common");

  const regions = [
    { name: "North America", score: 92, color: "#3D9A8B", borderClass: "group-hover:border-primary/50" },
    { name: "South America", score: 42, color: "#FF6B6B", borderClass: "group-hover:border-rose-500/40" },
    { name: "Europe", score: 85, color: "#4ECDC4", borderClass: "group-hover:border-teal-500/40" },
    { name: "Africa", score: 58, color: "#F59E0B", borderClass: "group-hover:border-amber-500/40" },
    { name: "Asia", score: 64, color: "#8B5CF6", borderClass: "group-hover:border-violet-500/40" },
    { name: "Oceania", score: 47, color: "#3B82F6", borderClass: "group-hover:border-blue-500/40" },
    { name: "Antarctica", score: 21, color: "#94A3B8", borderClass: "group-hover:border-slate-400/40" },
  ];

  return (
    <div className="space-y-8 pb-12 relative animate-in fade-in duration-700">
      {/* Background Mesh */}
      <div className="fixed inset-0 pointer-events-none -z-10 overflow-hidden opacity-20">
        <div className="absolute top-[10%] left-[20%] w-[40%] h-[40%] rounded-full bg-primary/10 blur-[120px]" />
        <div className="absolute bottom-[20%] right-[10%] w-[30%] h-[30%] rounded-full bg-blue-500/10 blur-[100px]" />
      </div>

      <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-4 px-2">
        <div>
          <h1 className="text-4xl font-black text-foreground uppercase tracking-tight leading-tight">{tGeo("title")}</h1>
          <p className="text-sm font-bold text-muted-foreground uppercase tracking-widest mt-1">{tGeo("subtitle")}</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex -space-x-2">
            {[1, 2, 3].map((i) => (
              <div key={i} className="size-8 rounded-full border-2 border-background bg-muted flex items-center justify-center text-[10px] font-black uppercase shadow-sm">
                {i === 1 ? 'US' : i === 2 ? 'TR' : 'DE'}
              </div>
            ))}
          </div>
          <span className="text-[10px] font-black text-muted-foreground uppercase tracking-widest bg-muted/50 px-3 py-1.5 rounded-full border border-border/50">Active Monitoring</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Map Explorer */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="lg:col-span-8 bg-card/50 backdrop-blur-xl border border-border/50 rounded-[3rem] p-6 lg:p-10 min-h-[500px] lg:min-h-[600px] flex flex-col relative overflow-hidden shadow-2xl"
        >
          <div className="flex items-center justify-between mb-8 relative z-20">
            <div className="max-w-[60%]">
              <h2 className="text-xl lg:text-2xl font-black text-foreground uppercase tracking-tight leading-none mb-3">{tGeo("heatmap_title")}</h2>
              <div className="flex items-center gap-2">
                <div className="size-2 rounded-full bg-primary animate-ping" />
                <span className="text-[10px] font-black text-primary uppercase tracking-widest">Real-time Node Distribution</span>
              </div>
            </div>
            <div className="flex gap-2">
              <button className="h-10 lg:h-12 px-4 lg:px-6 rounded-2xl bg-muted border border-border flex items-center gap-2 text-[10px] font-black uppercase tracking-widest hover:bg-sidebar-accent transition-all whitespace-nowrap">
                <Layers size={16} /> {tCommon("layers")}
              </button>
              <button className="size-10 lg:size-12 rounded-2xl bg-primary text-primary-foreground flex items-center justify-center shadow-lg shadow-primary/20 hover:scale-105 transition-transform">
                <Navigation size={20} />
              </button>
            </div>
          </div>
          
          <div className="flex-1 flex flex-col items-center justify-center relative z-10 cursor-grab active:cursor-grabbing">
            <RotatingEarth width={1000} height={600} />
            <div className="absolute bottom-0 lg:bottom-4 left-1/2 -translate-x-1/2 flex items-center gap-4 lg:gap-6 px-4 lg:px-6 py-2 lg:py-3 bg-card/80 backdrop-blur-xl border border-border/50 rounded-2xl shadow-2xl">
              <div className="flex items-center gap-2">
                <MousePointer2 size={14} className="text-primary" />
                <span className="text-[10px] font-black text-muted-foreground uppercase tracking-widest whitespace-nowrap">{tCommon("drag_to_rotate")}</span>
              </div>
              <div className="w-px h-4 bg-border hidden sm:block" />
              <div className="items-center gap-2 text-primary hidden sm:flex">
                <Zap size={14} />
                <span className="text-[10px] font-black uppercase tracking-widest">98.4% Accuracy</span>
              </div>
            </div>
          </div>

          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 size-[600px] bg-primary/5 blur-[150px] rounded-full pointer-events-none animate-pulse" />
        </motion.div>

        {/* Side Panel: Regional & Language */}
        <div className="lg:col-span-4 space-y-6">
          <div className="bg-card/50 backdrop-blur-xl border border-border/50 rounded-[2.5rem] p-6 lg:p-8 space-y-6 shadow-xl">
            <div>
              <h2 className="text-lg font-black text-foreground uppercase tracking-widest">{tGeo("regional_scores")}</h2>
              <p className="text-[10px] font-black text-muted-foreground uppercase tracking-[0.1em] mt-1">{tGeo("regional_subtitle")}</p>
            </div>
            
            <div className="space-y-4 max-h-[350px] lg:max-h-[400px] overflow-y-auto no-scrollbar pr-1">
              {regions.map((region, i) => (
                <RegionCard key={i} region={region} i={i} tGeo={tGeo} />
              ))}
            </div>

            <button className="w-full py-4 bg-primary text-primary-foreground rounded-2xl text-[10px] font-black uppercase tracking-[0.2em] shadow-lg shadow-primary/20 hover:opacity-90 transition-all flex items-center justify-center gap-2">
              {tGeo("view_city_breakdown")}
              <ArrowUpRight size={14} />
            </button>
          </div>

          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="bg-card/50 backdrop-blur-xl border border-border/50 rounded-[2.5rem] p-6 lg:p-8 shadow-xl"
          >
            <div className="flex items-center gap-3 mb-6">
              <div className="size-10 rounded-xl bg-accent/15 flex items-center justify-center text-accent">
                <Languages size={20} />
              </div>
              <div>
                <h2 className="text-sm font-black text-foreground uppercase tracking-widest">{tGeo("language_distribution")}</h2>
                <p className="text-[10px] font-black text-muted-foreground uppercase tracking-widest">{tGeo("language_subtitle")}</p>
              </div>
            </div>

            <div className="h-40 lg:h-48 w-full relative">
              <ResponsiveContainer width="100%" height="100%" minWidth={0} minHeight={0}>
                <PieChart>
                  <Pie
                    data={languageData}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={70}
                    paddingAngle={8}
                    dataKey="value"
                  >
                    {languageData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '12px', border: '1px solid hsl(var(--border))', fontSize: '10px', fontWeight: 'bold' }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div className="absolute inset-0 flex items-center justify-center flex-col pointer-events-none">
                <span className="text-lg lg:text-xl font-black text-foreground leading-none">65%</span>
                <span className="text-[8px] font-black text-muted-foreground uppercase tracking-widest mt-1">English</span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2 lg:gap-3 mt-6">
              {languageData.map((lang, i) => (
                <div key={i} className="flex items-center gap-2">
                  <div className="size-2 rounded-full" style={{ backgroundColor: lang.color }} />
                  <span className="text-[10px] font-black text-foreground uppercase tracking-tighter truncate">{lang.name}</span>
                  <span className="text-[10px] font-bold text-muted-foreground shrink-0">{lang.value}%</span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
