"use client";

import { useState } from "react";
import { ArrowRight, Eye, EyeOff } from "lucide-react";
import { useRouter } from "next/navigation";
import { AuthenticationError, login } from "@/lib/auth";

export function LoginForm({ dict, locale }: { dict: Record<string, string>; locale: string }) {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);
    try {
      await login(username, password);
      router.replace(`/${locale}/dashboard`);
    } catch (loginError) {
      setError(loginError instanceof AuthenticationError ? dict.invalid_credentials : dict.login_error);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form className="space-y-4 sm:space-y-5" onSubmit={handleSubmit}>
      <div className="space-y-2">
        <label className="text-sm font-medium text-slate-800 dark:text-slate-100" htmlFor="username">
          {dict.email}
        </label>
        <input
          id="username"
          type="text"
          autoComplete="username"
          value={username}
          onChange={(event) => setUsername(event.target.value)}
          placeholder={dict.username_placeholder}
          className="h-11 w-full rounded-xl border-slate-200 bg-white px-4 text-slate-950 shadow-sm placeholder:text-slate-400 focus:border-[#f45d12] focus:ring-[#f45d12]/20 dark:border-white/10 dark:bg-[#11161b] dark:text-white dark:placeholder:text-slate-500 sm:h-12"
          required
        />
      </div>
      <div className="space-y-2">
        <label className="text-sm font-medium text-slate-800 dark:text-slate-100" htmlFor="password">
          {dict.password}
        </label>
        <div className="relative">
          <input
            id="password"
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="••••••••"
            className="h-11 w-full rounded-xl border-slate-200 bg-white px-4 pr-12 text-slate-950 shadow-sm placeholder:text-slate-400 focus:border-[#f45d12] focus:ring-[#f45d12]/20 dark:border-white/10 dark:bg-[#11161b] dark:text-white dark:placeholder:text-slate-500 sm:h-12"
            required
          />
          <button
            type="button"
            onClick={() => setShowPassword((visible) => !visible)}
            className="absolute inset-y-0 right-0 flex w-12 items-center justify-center rounded-r-xl text-slate-400 hover:text-slate-700 dark:hover:text-white"
            aria-label={showPassword ? dict.hide_password : dict.show_password}
          >
            {showPassword ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
          </button>
        </div>
      </div>
      {error ? (
        <p className="rounded-xl border border-rose-200 bg-rose-50 px-3 py-2.5 text-sm text-rose-700 dark:border-rose-400/20 dark:bg-rose-400/10 dark:text-rose-200" role="alert">
          {error}
        </p>
      ) : null}
      <button
        type="submit"
        disabled={isSubmitting}
        className="group flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-[#f45d12] text-sm font-semibold text-white shadow-[0_10px_24px_rgba(244,93,18,0.25)] transition hover:bg-[#dc4f0d] focus-visible:ring-[#f45d12]/40 disabled:cursor-not-allowed disabled:opacity-60 sm:h-12"
      >
        <span>{isSubmitting ? dict.signing_in : dict.sign_in}</span>
        <ArrowRight className="size-4 transition-transform group-hover:translate-x-0.5" aria-hidden="true" />
      </button>
      <p className="hidden text-center text-xs leading-5 text-slate-500 dark:text-slate-400 sm:block">
        {dict.secure_access}
      </p>
    </form>
  );
}
