"use client";

import React, { useEffect, useRef, useState } from "react";
import { 
  Bell,
  Lock,
  Globe,
  RefreshCcw,
  ChevronDown,
  ChevronRight,
  Info,
  Check,
  UserPlus,
  Bot,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { motion, AnimatePresence } from "framer-motion";
import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams } from "next/navigation";
import { trackedProject } from "@/lib/mock-project";

const SettingItem = ({ icon: Icon, title, description, children, i, className, id }: any) => (
  <motion.div 
    id={id}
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
  const selectRef = useRef<HTMLDivElement>(null);
  const onOpenChangeRef = useRef(onOpenChange);

  useEffect(() => {
    onOpenChangeRef.current = onOpenChange;
  }, [onOpenChange]);

  const handleOpenChange = (nextOpen: boolean) => {
    setIsOpen(nextOpen);
    onOpenChange?.(nextOpen);
  };

  useEffect(() => {
    if (!isOpen) return;

    const handlePointerDown = (event: PointerEvent) => {
      if (!selectRef.current?.contains(event.target as Node)) {
        setIsOpen(false);
        onOpenChangeRef.current?.(false);
      }
    };
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setIsOpen(false);
        onOpenChangeRef.current?.(false);
      }
    };

    document.addEventListener("pointerdown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("pointerdown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  return (
    <div ref={selectRef} className={cn("relative", isOpen && "z-[120]")}>
      <button
        type="button"
        aria-haspopup="listbox"
        aria-expanded={isOpen}
        onClick={() => handleOpenChange(!isOpen)}
        className="inline-flex h-12 w-full items-center justify-between rounded-xl border border-border bg-muted px-5 text-left text-[10px] font-black uppercase tracking-[0.2em] outline-none transition-all hover:border-primary/50 hover:bg-sidebar-accent focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-[0.98] md:w-52"
      >
        <span className="truncate pr-2">{value}</span>
        <ChevronDown className={cn("shrink-0 transition-transform duration-300", isOpen ? "rotate-180" : "rotate-0")} size={14} />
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
                    type="button"
                    role="option"
                    aria-selected={value === opt}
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
  const params = useParams();
  const locale = (params.locale as string) || "en";
  const [notifications, setNotifications] = useState(true);
  const [frequency, setFrequency] = useState("Daily");
  const [isFrequencyOpen, setIsFrequencyOpen] = useState(false);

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
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
        <div className="lg:col-span-2 space-y-6">
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-4"
          >
            <SettingItem
              i={0}
              id="project-identity"
              icon={Globe}
              title={tSettings("identity_title")}
              description={tSettings("identity_desc")}
            >
              <Link
                href="#project-identity"
                className="inline-flex h-12 w-full items-center justify-between rounded-xl border border-border bg-muted px-5 text-[10px] font-black uppercase tracking-[0.2em] transition-all hover:border-primary/50 hover:bg-sidebar-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-[0.98] md:w-52"
              >
                Edit Profile <ChevronRight size={14} />
              </Link>
            </SettingItem>

            <SettingItem
              i={1}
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
              i={2}
              icon={Bell}
              title={tSettings("notifications_title")}
              description={tSettings("notifications_desc")}
            >
              <button
                onClick={() => setNotifications(!notifications)}
                type="button"
                aria-pressed={notifications}
                className={cn(
                  "relative h-8 w-16 rounded-full p-1 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-95",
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

            <SettingItem
              i={3}
              id="access-permissions"
              icon={Lock}
              title={tSettings("access_title")}
              description={tSettings("access_desc")}
            >
              <Link
                href="#access-permissions"
                className="inline-flex h-12 w-full items-center justify-between rounded-xl border border-border bg-muted px-5 text-[10px] font-black uppercase tracking-[0.2em] transition-all hover:border-primary/50 hover:bg-sidebar-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-[0.98] md:w-52"
              >
                <span className="inline-flex items-center gap-2"><UserPlus size={14} /> Manage Access</span>
                <ChevronRight size={14} />
              </Link>
            </SettingItem>

            <SettingItem
              i={4}
              icon={Bot}
              title="AI Pipeline"
              description="Manage content types, criteria mapping, and prompt templates for the AI scoring pipeline."
            >
              <Link
                href={`/${locale}/admin/ai-pipeline`}
                className="inline-flex h-12 w-full items-center justify-between rounded-xl border border-primary bg-primary px-5 text-[10px] font-black uppercase tracking-[0.2em] text-primary-foreground transition-all hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-[0.98] md:w-52"
              >
                Open Pipeline <ChevronRight size={14} />
              </Link>
            </SettingItem>
          </motion.div>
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
                { label: "Domain", value: trackedProject.domain, color: "text-foreground" },
                { label: "Last Scan", value: trackedProject.lastScan, color: "text-muted-foreground" },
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

    </div>
  );
}
