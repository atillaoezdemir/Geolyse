"use client";

import React, { useState } from "react";
import { 
  Settings, 
  Trash2, 
  Save, 
  Bell,
  Lock,
  Globe,
  RefreshCcw,
  ChevronRight,
  ShieldAlert,
  Info,
  Check,
  ToggleLeft,
  ToggleRight,
  Database,
  ShieldCheck,
  UserPlus
} from "lucide-react";
import { cn } from "@/lib/utils";
import { motion, AnimatePresence } from "framer-motion";
import { useTranslations } from "next-intl";

const SettingItem = ({ icon: Icon, title, description, children, i, className }: any) => (
  <motion.div 
    initial={{ opacity: 0, y: 10 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.3, delay: i * 0.1 }}
    className={cn(
      "p-8 bg-card/40 backdrop-blur-xl border border-border/50 rounded-[2.5rem] flex flex-col md:flex-row md:items-center justify-between gap-6 hover:border-primary/50 transition-all duration-500 group relative shadow-xl overflow-visible",
      className
    )}
  >
    {/* Isolated Overflow for Mesh Glow */}
    <div className="absolute inset-0 overflow-hidden rounded-[2.5rem] pointer-events-none">
      <div className="absolute top-0 left-0 w-24 h-24 bg-primary/5 blur-3xl rounded-full -translate-x-12 -translate-y-12 group-hover:bg-primary/10 transition-colors" />
    </div>
    
    <div className="flex gap-6 max-w-xl relative z-10">
      <div className="size-14 rounded-2xl bg-muted border border-border flex items-center justify-center text-primary shrink-0 group-hover:scale-110 transition-transform shadow-inner">
        <Icon size={28} />
      </div>
      <div className="space-y-1">
        <h3 className="text-xl font-black text-foreground uppercase tracking-tight leading-none mb-2">{title}</h3>
        <p className="text-sm font-bold text-muted-foreground leading-relaxed">{description}</p>
      </div>
    </div>
    <div className="flex items-center gap-4 shrink-0 relative z-20">
      {children}
    </div>
  </motion.div>
);

const CustomSelect = ({ value, options, onChange, onOpenChange }: any) => {
  const [isOpen, setIsOpen] = useState(false);

  const handleOpenChange = (nextOpen: boolean) => {
    setIsOpen(nextOpen);
    onOpenChange?.(nextOpen);
  };

  return (
    <div className={cn("relative", isOpen && "z-[120]")}>
      <button 
        onClick={() => handleOpenChange(!isOpen)}
        className="h-12 pl-6 pr-12 bg-muted border border-border rounded-xl text-[10px] font-black uppercase tracking-[0.2em] outline-none focus:ring-2 focus:ring-primary/20 flex items-center justify-between min-w-[200px] hover:bg-sidebar-accent transition-all relative z-10"
      >
        <span className="truncate pr-2">{value}</span>
        <ChevronRight className={cn("absolute right-4 transition-transform duration-300", isOpen ? "rotate-90" : "rotate-0")} size={14} />
      </button>
      <AnimatePresence>
        {isOpen && (
          <>
            <div className="fixed inset-0 z-40" onClick={() => handleOpenChange(false)} />
            <motion.div 
              initial={{ opacity: 0, y: 10, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 10, scale: 0.95 }}
              className="absolute top-full left-0 mt-2 w-full min-w-[220px] bg-card border border-border rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.3)] z-[130] overflow-hidden backdrop-blur-3xl"
            >
              <div className="p-1">
                {options.map((opt: string) => (
                  <button
                    key={opt}
                    onClick={() => {
                      onChange(opt);
                      handleOpenChange(false);
                    }}
                    className={cn(
                      "w-full px-5 py-3.5 text-[10px] font-black uppercase tracking-widest text-left transition-all flex items-center justify-between rounded-xl mb-0.5 last:mb-0",
                      value === opt ? "bg-primary text-primary-foreground shadow-lg shadow-primary/20" : "text-muted-foreground hover:bg-primary/10 hover:text-primary"
                    )}
                  >
                    {opt}
                    {value === opt && <Check size={14} />}
                  </button>
                ))}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
};

export default function ProjectSettingsPage() {
  const tSettings = useTranslations("settings");
  const tCommon = useTranslations("common");
  const [notifications, setNotifications] = useState(true);
  const [activeTab, setActiveTab] = useState("general");
  const [sector, setSector] = useState("E-Commerce");
  const [frequency, setFrequency] = useState("Daily");
  const [isFrequencyOpen, setIsFrequencyOpen] = useState(false);

  const tabs = [
    { id: "general", label: "General", icon: Settings },
    { id: "scan", label: "Scanning", icon: RefreshCcw },
    { id: "notifications", label: "Alerts", icon: Bell },
    { id: "security", label: "Security", icon: Lock },
  ];

  return (
    <div className="space-y-8 pb-32 relative">
      <div className="fixed inset-0 pointer-events-none -z-10 overflow-hidden opacity-20">
        <div className="absolute top-[30%] right-[10%] w-[40%] h-[40%] rounded-full bg-primary/10 blur-[120px]" />
        <div className="absolute bottom-[10%] left-[20%] w-[30%] h-[30%] rounded-full bg-blue-500/10 blur-[100px]" />
      </div>

      <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
        <div>
          <h1 className="text-4xl font-black text-foreground uppercase tracking-tight">{tSettings("title")}</h1>
          <p className="text-sm font-bold text-muted-foreground uppercase tracking-widest mt-1">{tSettings("subtitle")}</p>
        </div>
        
        <div className="bg-muted p-1.5 rounded-2xl flex gap-1 border border-border overflow-x-auto no-scrollbar">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest flex items-center gap-2 transition-all whitespace-nowrap",
                activeTab === tab.id 
                  ? "bg-card text-primary shadow-lg" 
                  : "text-muted-foreground hover:text-foreground hover:bg-card/50"
              )}
            >
              <tab.icon size={14} />
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
        <div className="lg:col-span-2 space-y-6">
          <AnimatePresence mode="wait">
            {activeTab === "general" && (
              <motion.div 
                key="general"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="space-y-4"
              >
                <SettingItem 
                  i={0}
                  icon={Globe} 
                  title={tSettings("identity_title")} 
                  description={tSettings("identity_desc")}
                >
                  <button className="h-12 px-6 bg-muted border border-border rounded-xl text-[10px] font-black uppercase tracking-[0.2em] hover:bg-sidebar-accent transition-all flex items-center gap-2">
                    Edit Profile <ChevronRight size={14} />
                  </button>
                </SettingItem>

                <SettingItem 
                  i={1}
                  icon={Database} 
                  title="Project Sector" 
                  description="Select your industry to improve AI engine benchmarking accuracy."
                >
                  <CustomSelect 
                    value={sector} 
                    options={["E-Commerce", "SaaS / Tech", "Finance"]} 
                    onChange={setSector} 
                  />
                </SettingItem>
              </motion.div>
            )}

            {activeTab === "scan" && (
              <motion.div 
                key="scan"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="space-y-4"
              >
                <SettingItem 
                  i={0}
                  icon={RefreshCcw} 
                  title={tSettings("scan_title")} 
                  description={tSettings("scan_desc")}
                  className={cn(isFrequencyOpen && "z-[140]")}
                >
                  <CustomSelect 
                    value={frequency} 
                    options={[tSettings("daily"), tSettings("weekly"), tSettings("monthly")]} 
                    onChange={setFrequency} 
                    onOpenChange={setIsFrequencyOpen}
                  />
                </SettingItem>

                <SettingItem 
                  i={1}
                  icon={ShieldCheck} 
                  title="Engine Deep Scan" 
                  description="Enable comprehensive analysis for Perplexity and Gemini models (Credit intensive)."
                >
                   <button className="w-16 h-8 rounded-full bg-primary p-1 flex items-center justify-end">
                      <div className="size-6 bg-white rounded-full shadow-inner" />
                   </button>
                </SettingItem>
              </motion.div>
            )}

            {activeTab === "notifications" && (
              <motion.div 
                key="notifications"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="space-y-4"
              >
                <SettingItem 
                  i={0}
                  icon={Bell} 
                  title={tSettings("notifications_title")} 
                  description={tSettings("notifications_desc")}
                >
                  <button 
                    onClick={() => setNotifications(!notifications)}
                    className={cn(
                      "w-16 h-8 rounded-full transition-all relative p-1",
                      notifications ? "bg-primary shadow-lg shadow-primary/20" : "bg-muted border border-border"
                    )}
                  >
                    <motion.div 
                      animate={{ x: notifications ? 32 : 0 }}
                      className="size-6 bg-white rounded-full shadow-md flex items-center justify-center"
                    >
                      {notifications && <Check size={12} className="text-primary" />}
                    </motion.div>
                  </button>
                </SettingItem>
              </motion.div>
            )}

            {activeTab === "security" && (
              <motion.div 
                key="security"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="space-y-4"
              >
                <SettingItem 
                  i={0}
                  icon={Lock} 
                  title={tSettings("privacy_title")} 
                  description={tSettings("privacy_desc")}
                >
                  <button className="h-12 px-6 bg-muted border border-border rounded-xl text-[10px] font-black uppercase tracking-[0.2em] hover:bg-sidebar-accent transition-all flex items-center gap-2">
                    <UserPlus size={14} /> {tCommon("actions")}
                  </button>
                </SettingItem>

                <motion.div 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.5 }}
                  className="p-10 bg-rose-500/5 border border-rose-500/10 rounded-[2.5rem] flex flex-col md:flex-row md:items-center justify-between gap-8 relative overflow-hidden group shadow-2xl shadow-rose-500/5"
                >
                  <div className="absolute top-0 right-0 w-64 h-64 bg-rose-500/5 blur-[80px] -mr-32 -mt-32 pointer-events-none" />
                  <div className="space-y-3 relative z-10">
                    <div className="flex items-center gap-3">
                      <div className="size-10 rounded-xl bg-rose-500/10 flex items-center justify-center text-rose-500">
                        <ShieldAlert size={20} />
                      </div>
                      <h2 className="text-2xl font-black text-rose-500 uppercase tracking-tight">{tSettings("danger_zone")}</h2>
                    </div>
                    <p className="text-sm font-bold text-muted-foreground max-w-md">{tSettings("danger_desc")}</p>
                  </div>
                  <button className="relative z-10 h-14 px-8 bg-rose-500 text-white rounded-2xl text-[10px] font-black uppercase tracking-[0.2em] hover:bg-rose-600 transition-all shadow-xl shadow-rose-500/20 flex items-center gap-2 group-hover:scale-105">
                    <Trash2 size={16} />
                    {tSettings("delete_project")}
                  </button>
                </motion.div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        <div className="space-y-6">
          <motion.div 
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-card/50 backdrop-blur-xl border border-border/50 rounded-[2.5rem] p-8 shadow-xl"
          >
            <h3 className="text-sm font-black text-foreground uppercase tracking-widest mb-6 flex items-center gap-2">
              <Info size={16} className="text-primary" />
              Quick Summary
            </h3>
            <div className="space-y-4">
              {[
                { label: "Scan Status", value: "Active", color: "text-emerald-500" },
                { label: "Engines", value: "4/4 Active", color: "text-primary" },
                { label: "Target", value: "shop.example.com", color: "text-foreground" },
                { label: "Last Saved", value: "2 hours ago", color: "text-muted-foreground" },
              ].map((info, i) => (
                <div key={i} className="flex justify-between items-center py-3 border-b border-border/50 last:border-0">
                  <span className="text-[10px] font-black text-muted-foreground uppercase tracking-widest">{info.label}</span>
                  <span className={cn("text-xs font-black", info.color)}>{info.value}</span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>

      <motion.div 
        initial={{ y: 100 }}
        animate={{ y: 0 }}
        className="fixed bottom-12 left-1/2 -translate-x-1/2 z-50 w-full max-w-screen-xl px-4 flex justify-center lg:justify-end"
      >
        <button className="h-16 px-10 bg-primary text-primary-foreground rounded-2xl text-[11px] font-black uppercase tracking-[0.25em] hover:scale-105 transition-all shadow-2xl shadow-primary/40 flex items-center gap-3">
          <Save size={20} />
          {tSettings("save_changes")}
        </button>
      </motion.div>
    </div>
  );
}
