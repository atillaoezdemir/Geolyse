"use client";

import React, { useState, useEffect } from "react";
import { 
  ArrowLeft, 
  Globe, 
  Search, 
  Zap, 
  CheckCircle2, 
  ArrowRight,
  ShieldCheck,
  Layout
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";

export default function CreateProjectPage() {
  const params = useParams();
  const router = useRouter();
  const locale = params.locale as string;

  const [url, setUrl] = useState("");
  const [projectName, setProjectName] = useState("");
  const [isVerifying, setIsVerifying] = useState(false);
  const [isVerified, setIsVerified] = useState(false);

  // Auto-generate project name from URL
  useEffect(() => {
    if (url.includes(".")) {
      const name = url.split(".")[1] || url.split(".")[0];
      setProjectName(name.charAt(0).toUpperCase() + name.slice(1));
    }
  }, [url]);

  const handleCreate = async () => {
    setIsVerifying(true);
    // Simulate real-time URL verification and project setup
    setTimeout(() => {
      setIsVerifying(false);
      setIsVerified(true);
      setTimeout(() => {
        router.push(`/${locale}/projects/1`); // Redirect to the newly created project detail
      }, 1000);
    }, 2000);
  };

  const dict: any = {
    tr: { back: "İptal Et", title: "Yeni Proje Başlat", sub: "Analiz etmek istediğiniz web sitesinin URL'sini girin.", url_label: "SİTE URL'Sİ", name_label: "PROJE ADI", start: "Analizi Başlat", verifying: "URL Doğrulanıyor...", success: "Proje Hazır!" },
    en: { back: "Cancel", title: "Launch New Project", sub: "Enter the URL of the website you want to analyze.", url_label: "WEBSITE URL", name_label: "PROJECT NAME", start: "Start Analysis", verifying: "Verifying URL...", success: "Project Ready!" },
    de: { back: "Abbrechen", title: "Neues Projekt starten", sub: "Geben Sie die URL der Website ein, die Sie analysieren möchten.", url_label: "WEBSITE-URL", name_label: "PROJEKTNAME", start: "Analyse starten", verifying: "URL wird verifiziert...", success: "Projekt bereit!" }
  }[locale] || { back: "Cancel", title: "Launch New Project", sub: "Enter the URL of the website you want to analyze." };

  return (
    <div className="max-w-3xl mx-auto py-12 animate-in fade-in zoom-in duration-700">
      {/* Top Bar */}
      <div className="mb-12">
        <Link 
          href={`/${locale}/projects`}
          className="inline-flex items-center gap-2 text-sm font-bold text-muted-foreground hover:text-rose-500 transition-colors group"
        >
          <ArrowLeft size={16} className="group-hover:-translate-x-1 transition-transform" />
          {dict.back}
        </Link>
      </div>

      <div className="bg-card border border-border rounded-[3rem] p-8 md:p-16 shadow-2xl shadow-primary/5 relative overflow-hidden">
        {/* Decorative Background Elements */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 blur-[100px] -mr-32 -mt-32" />
        <div className="absolute bottom-0 left-0 w-64 h-64 bg-accent/5 blur-[100px] -ml-32 -mb-32" />

        <div className="relative space-y-12">
          {/* Header */}
          <div className="text-center space-y-4">
            <div className="inline-flex size-20 rounded-[2rem] bg-primary/10 text-primary items-center justify-center mb-4 animate-bounce-subtle">
              <Zap size={40} fill="currentColor" />
            </div>
            <h1 className="text-4xl font-black text-foreground tracking-tight uppercase">{dict.title}</h1>
            <p className="text-muted-foreground font-medium text-lg max-w-md mx-auto leading-relaxed">
              {dict.sub}
            </p>
          </div>

          {/* Form Content */}
          <div className="space-y-8">
            <div className="space-y-3">
              <label className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground ml-2">
                {dict.url_label}
              </label>
              <div className="relative group">
                <Globe className="absolute left-6 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={20} />
                <input 
                  type="text" 
                  placeholder="https://example.com"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  className="w-full h-20 bg-background border-2 border-border rounded-[2rem] pl-16 pr-6 text-xl font-bold focus:ring-8 focus:ring-primary/5 focus:border-primary outline-none transition-all placeholder:opacity-30"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-4">
              <div className="space-y-3">
                <label className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground ml-2">
                  {dict.name_label}
                </label>
                <div className="relative group">
                  <Layout className="absolute left-6 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={20} />
                  <input 
                    type="text" 
                    value={projectName}
                    onChange={(e) => setProjectName(e.target.value)}
                    className="w-full h-16 bg-background/50 border border-border rounded-2xl pl-16 pr-6 text-base font-bold focus:border-primary outline-none transition-all"
                  />
                </div>
              </div>
              
              <div className="flex flex-col justify-end">
                <button 
                  disabled={!url || isVerifying || isVerified}
                  onClick={handleCreate}
                  className={cn(
                    "w-full h-16 rounded-2xl font-black uppercase tracking-wider text-sm transition-all duration-500 flex items-center justify-center gap-3 shadow-xl overflow-hidden relative",
                    isVerified 
                      ? "bg-emerald-500 text-white" 
                      : "bg-primary text-primary-foreground hover:scale-[1.02] active:scale-[0.98] disabled:opacity-50 disabled:grayscale"
                  )}
                >
                  {isVerifying ? (
                    <>
                      <div className="size-5 border-2 border-primary-foreground/30 border-t-primary-foreground rounded-full animate-spin" />
                      {dict.verifying}
                    </>
                  ) : isVerified ? (
                    <>
                      <CheckCircle2 size={20} />
                      {dict.success}
                    </>
                  ) : (
                    <>
                      {dict.start}
                      <ArrowRight size={20} className="group-hover:translate-x-1 transition-transform" />
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>

          {/* Quick Tips */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-8">
            {[
              { icon: ShieldCheck, label: "Secure Scan" },
              { icon: Zap, label: "Instant Results" },
              { icon: Search, label: "SEO Optimized" }
            ].map((tip, i) => (
              <div key={i} className="flex items-center justify-center gap-2 p-4 bg-muted/30 rounded-2xl border border-border/50 text-[10px] font-black uppercase tracking-widest text-muted-foreground">
                <tip.icon size={14} className="text-primary" />
                {tip.label}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
