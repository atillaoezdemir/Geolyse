"use client";

import React, { useState } from "react";
import { 
  User, 
  Mail, 
  Lock, 
  ArrowRight, 
  Code, 
  Globe,
  ShieldCheck,
  CheckCircle2
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useRouter } from "next/navigation";
import Link from "next/link";

export function RegisterForm({ dict, locale }: { dict: any; locale: string }) {
  const [isLoading, setIsLoading] = useState(false);
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    // Simulate API call
    setTimeout(() => {
      setIsLoading(false);
      router.push(`/${locale}/dashboard`);
    }, 1500);
  };

  return (
    <div className="w-full bg-card/60 backdrop-blur-2xl border border-white/10 rounded-[2.5rem] p-8 md:p-10 shadow-2xl shadow-black/20">
      <div className="text-center mb-10">
        <div className="inline-flex items-center justify-center size-14 rounded-2xl bg-primary/10 text-primary mb-6 animate-bounce-subtle">
          <ShieldCheck size={32} />
        </div>
        <h1 className="text-3xl font-black text-foreground tracking-tight mb-2 uppercase">
          {dict.register_title}
        </h1>
        <p className="text-muted-foreground font-medium text-sm">
          {dict.register_sub}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        <div className="space-y-1.5">
          <label className="text-xs font-black uppercase tracking-widest text-muted-foreground ml-1">
            {dict.full_name}
          </label>
          <div className="relative group">
            <User className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={18} />
            <input 
              required
              type="text" 
              placeholder="John Doe"
              className="w-full h-14 bg-background/50 border border-white/10 rounded-2xl pl-12 pr-4 text-sm font-bold focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all"
            />
          </div>
        </div>

        <div className="space-y-1.5">
          <label className="text-xs font-black uppercase tracking-widest text-muted-foreground ml-1">
            {dict.email}
          </label>
          <div className="relative group">
            <Mail className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={18} />
            <input 
              required
              type="email" 
              placeholder="name@company.com"
              className="w-full h-14 bg-background/50 border border-white/10 rounded-2xl pl-12 pr-4 text-sm font-bold focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <label className="text-xs font-black uppercase tracking-widest text-muted-foreground ml-1">
              {dict.password}
            </label>
            <div className="relative group">
              <Lock className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={18} />
              <input 
                required
                type="password" 
                placeholder="••••••••"
                className="w-full h-14 bg-background/50 border border-white/10 rounded-2xl pl-12 pr-4 text-sm font-bold focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all"
              />
            </div>
          </div>
          <div className="space-y-1.5">
            <label className="text-xs font-black uppercase tracking-widest text-muted-foreground ml-1">
              {dict.confirm_password}
            </label>
            <div className="relative group">
              <Lock className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors" size={18} />
              <input 
                required
                type="password" 
                placeholder="••••••••"
                className="w-full h-14 bg-background/50 border border-white/10 rounded-2xl pl-12 pr-4 text-sm font-bold focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all"
              />
            </div>
          </div>
        </div>

        <div className="flex items-start gap-3 p-1">
          <div className="mt-1">
            <CheckCircle2 size={14} className="text-primary" />
          </div>
          <p className="text-[10px] font-bold text-muted-foreground leading-relaxed">
            {dict.terms}
          </p>
        </div>

        <button 
          disabled={isLoading}
          className="w-full h-14 bg-primary text-primary-foreground rounded-2xl font-black uppercase tracking-wider text-sm hover:opacity-90 transition-all shadow-xl shadow-primary/20 flex items-center justify-center gap-2 group"
        >
          {isLoading ? (
            <div className="size-5 border-2 border-primary-foreground/30 border-t-primary-foreground rounded-full animate-spin" />
          ) : (
            <>
              {dict.create_account}
              <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
            </>
          )}
        </button>
      </form>

      <div className="mt-8">
        <div className="relative mb-8">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-white/10"></div>
          </div>
          <div className="relative flex justify-center text-[10px] uppercase font-black tracking-widest">
            <span className="bg-card px-4 text-muted-foreground">Or continue with</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <button className="h-12 border border-white/10 rounded-xl flex items-center justify-center gap-3 hover:bg-white/5 transition-all font-bold text-xs uppercase tracking-tight">
            <Globe size={18} className="text-rose-500" />
            Google
          </button>
          <button className="h-12 border border-white/10 rounded-xl flex items-center justify-center gap-3 hover:bg-white/5 transition-all font-bold text-xs uppercase tracking-tight">
            <Code size={18} />
            GitHub
          </button>
        </div>
      </div>

      <p className="text-center mt-10 text-xs font-bold text-muted-foreground">
        {dict.have_account}{" "}
        <Link href={`/${locale}/auth/login`} className="text-primary hover:underline underline-offset-4">
          {dict.sign_in}
        </Link>
      </p>
    </div>
  );
}
