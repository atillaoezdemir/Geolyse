"use client";

import { type FormEvent, type ReactNode, useEffect, useMemo, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  KeyRound,
  LoaderCircle,
  RotateCcw,
  Save,
  ShieldCheck,
  UserRound,
} from "lucide-react";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";

import { changeCurrentPassword, updateCurrentProfile } from "@/api/auth";
import { ApiError } from "@/api/client";
import type { AdminProfileUpdate } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { useProfile } from "@/hooks/use-profile";
import { logout } from "@/lib/auth";

type Feedback = { type: "success" | "error"; text: string };
type ProfileField = "username" | "email";

export default function AccountPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const t = useTranslations("account");
  const profile = useProfile();
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [savedFirstName, setSavedFirstName] = useState("");
  const [savedLastName, setSavedLastName] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [savedUsername, setSavedUsername] = useState("");
  const [savedEmail, setSavedEmail] = useState("");
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Partial<Record<ProfileField, string>>>({});
  const [showPasswordForm, setShowPasswordForm] = useState(true);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [passwordConfirmation, setPasswordConfirmation] = useState("");
  const [changingPassword, setChangingPassword] = useState(false);
  const [passwordError, setPasswordError] = useState("");

  useEffect(() => {
    const fn = window.localStorage.getItem("geolyse.admin_first_name") || "";
    const ln = window.localStorage.getItem("geolyse.admin_last_name") || "";
    setFirstName(fn);
    setLastName(ln);
    setSavedFirstName(fn);
    setSavedLastName(ln);
  }, []);

  useEffect(() => {
    if (!profile.data) return;
    const nextEmail = profile.data.email ?? "";
    const nextFirstName = profile.data.first_name ?? (typeof window !== "undefined" ? window.localStorage.getItem("geolyse.admin_first_name") : null) ?? "";
    const nextLastName = profile.data.last_name ?? (typeof window !== "undefined" ? window.localStorage.getItem("geolyse.admin_last_name") : null) ?? "";
    setUsername(profile.data.username);
    setEmail(nextEmail);
    setFirstName(nextFirstName);
    setLastName(nextLastName);
    setSavedUsername(profile.data.username);
    setSavedEmail(nextEmail);
    setSavedFirstName(nextFirstName);
    setSavedLastName(nextLastName);
  }, [profile.data]);

  const fullName = `${firstName.trim()} ${lastName.trim()}`.trim();
  const displayName = fullName || username || profile.data?.username || "Admin";

  const normalizedUsername = username.trim();
  const normalizedEmail = email.trim().toLocaleLowerCase();
  const firstNameDirty = firstName.trim() !== savedFirstName;
  const lastNameDirty = lastName.trim() !== savedLastName;
  const usernameDirty = normalizedUsername !== savedUsername;
  const emailDirty = normalizedEmail !== savedEmail;
  const isDirty = usernameDirty || emailDirty || firstNameDirty || lastNameDirty;
  const usernameValid = normalizedUsername.length > 0 && normalizedUsername.length <= 100;
  const emailValid = !emailDirty || isValidEmail(normalizedEmail);
  const canSave = isDirty && usernameValid && emailValid && !saving;
  const passwordChecks = [
    { label: t("password_rule_length"), state: newPassword.length === 0 ? "pending" : newPassword.length >= 12 },
    { label: t("password_rule_different"), state: newPassword.length === 0 || currentPassword.length === 0 ? "pending" : newPassword !== currentPassword },
    { label: t("password_rule_match"), state: passwordConfirmation.length === 0 ? "pending" : newPassword === passwordConfirmation },
  ] as const;
  const canUpdatePassword = passwordChecks.every((check) => check.state === true) && Boolean(currentPassword) && !changingPassword;

  const createdAt = useMemo(() => {
    if (!profile.data) return "";
    return new Intl.DateTimeFormat(locale === "de" ? "de-DE" : "en-GB", {
      dateStyle: "long",
      timeStyle: "short",
    }).format(new Date(profile.data.created_at));
  }, [locale, profile.data]);

  function resetProfile() {
    setFirstName(savedFirstName);
    setLastName(savedLastName);
    setUsername(savedUsername);
    setEmail(savedEmail);
    setFieldErrors({});
    setFeedback(null);
  }

  async function saveProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const errors: Partial<Record<ProfileField, string>> = {};
    if (!usernameValid) errors.username = t("username_error");
    if (!emailValid) errors.email = t("email_error");
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0 || !isDirty) return;

    const values: AdminProfileUpdate = {};
    if (usernameDirty) values.username = normalizedUsername;
    if (emailDirty) values.email = normalizedEmail;
    if (firstNameDirty) values.first_name = firstName.trim();
    if (lastNameDirty) values.last_name = lastName.trim();

    setSaving(true);
    setFeedback(null);
    try {
      const updated = await updateCurrentProfile(values);
      const updatedEmail = updated.email ?? "";
      const updatedFirstName = updated.first_name ?? firstName.trim();
      const updatedLastName = updated.last_name ?? lastName.trim();

      setUsername(updated.username);
      setEmail(updatedEmail);
      setFirstName(updatedFirstName);
      setLastName(updatedLastName);
      setSavedUsername(updated.username);
      setSavedEmail(updatedEmail);
      setSavedFirstName(updatedFirstName);
      setSavedLastName(updatedLastName);

      window.localStorage.setItem("geolyse.admin_first_name", updatedFirstName);
      window.localStorage.setItem("geolyse.admin_last_name", updatedLastName);

      setFieldErrors({});
      setFeedback({ type: "success", text: t("saved_success") });
      window.dispatchEvent(new Event("geolyse:profile-updated"));
    } catch (reason) {
      const backendFields = validationFields(reason);
      setFieldErrors({
        ...(backendFields.has("username") ? { username: t("username_error") } : {}),
        ...(backendFields.has("email") ? { email: t("email_error") } : {}),
      });
      setFeedback({ type: "error", text: t("saved_error") });
    } finally {
      setSaving(false);
    }
  }

  function closePasswordForm() {
    setCurrentPassword("");
    setNewPassword("");
    setPasswordConfirmation("");
    setPasswordError("");
  }

  async function changePassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPasswordError("");
    if (newPassword.length < 12) {
      setPasswordError(t("password_length_error"));
      return;
    }
    if (newPassword !== passwordConfirmation) {
      setPasswordError(t("password_match_error"));
      return;
    }
    if (newPassword === currentPassword) {
      setPasswordError(t("password_reuse_error"));
      return;
    }

    setChangingPassword(true);
    try {
      await changeCurrentPassword({
        current_password: currentPassword,
        new_password: newPassword,
        new_password_confirmation: passwordConfirmation,
      });
      await logout();
      router.replace(`/${locale}/auth/login?passwordChanged=1`);
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 400) {
        setPasswordError(
          reason.message.toLocaleLowerCase().includes("current password")
            ? t("current_password_error")
            : t("password_reuse_error"),
        );
      } else {
        setPasswordError(t("password_change_error"));
      }
    } finally {
      setChangingPassword(false);
    }
  }

  if (profile.isLoading || profile.error || !profile.data) {
    return (
      <ResourceState
        loading={profile.isLoading}
        error={profile.error}
        onRetry={profile.reload}
        loadingLabel={t("loading")}
        errorTitle={t("load_error")}
        retryLabel={t("retry")}
      />
    );
  }

  return (
    <div className="w-full space-y-6 md:space-y-8">
      <header className="relative overflow-hidden rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="absolute -right-16 -top-20 size-56 rounded-full border-[28px] border-primary/10" />
        <div className="relative flex flex-col gap-5 sm:flex-row sm:items-center">
          <ProfileAvatar name={displayName} large />
          <div className="min-w-0">
            <p className="text-xs font-semibold uppercase tracking-wider text-primary">{t("eyebrow")}</p>
            <h1 className="mt-1 truncate text-2xl font-bold tracking-tight md:text-3xl">{displayName}</h1>
            <p className="mt-1.5 text-sm text-muted-foreground">
              {fullName ? <span className="font-medium text-foreground/80">@{username} · </span> : null}
              {profile.data.email || t("profile_email_empty")}
            </p>
          </div>
          <p className="max-w-md text-sm text-muted-foreground sm:ml-auto sm:text-right">{t("subtitle")}</p>
        </div>
      </header>

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1.15fr)_minmax(22rem,0.85fr)]">
      <form className={`space-y-5 ${showPasswordForm ? "xl:col-span-2" : ""}`} onSubmit={(event) => void saveProfile(event)} noValidate>
        <Section icon={<UserRound size={20} />} title={t("personal_title")}>
          <div className="grid gap-5 md:grid-cols-2">
            <Field label={t("first_name_label")} id="first-name-field">
              <input
                id="first-name"
                autoComplete="given-name"
                maxLength={60}
                placeholder={locale === "de" ? "z. B. Max" : "e.g. John"}
                value={firstName}
                onChange={(event) => setFirstName(event.target.value)}
                className={inputClasses(false)}
              />
            </Field>

            <Field label={t("last_name_label")} id="last-name-field">
              <input
                id="last-name"
                autoComplete="family-name"
                maxLength={60}
                placeholder={locale === "de" ? "z. B. Mustermann" : "e.g. Doe"}
                value={lastName}
                onChange={(event) => setLastName(event.target.value)}
                className={inputClasses(false)}
              />
            </Field>

            <Field label={t("username_label")} error={fieldErrors.username} id="username-error">
              <input
                id="username"
                autoComplete="username"
                maxLength={100}
                required
                value={username}
                onChange={(event) => {
                  setUsername(event.target.value);
                  setFieldErrors((current) => ({ ...current, username: undefined }));
                }}
                aria-invalid={Boolean(fieldErrors.username)}
                aria-describedby={fieldErrors.username ? "username-error" : undefined}
                className={inputClasses(Boolean(fieldErrors.username))}
              />
            </Field>

            <Field label={t("email_label")} error={fieldErrors.email} id="email-error">
              <input
                id="email"
                type="email"
                autoComplete="email"
                maxLength={320}
                required
                value={email}
                onChange={(event) => {
                  setEmail(event.target.value);
                  setFieldErrors((current) => ({ ...current, email: undefined }));
                }}
                aria-invalid={Boolean(fieldErrors.email)}
                aria-describedby={fieldErrors.email ? "email-error" : "email-note"}
                className={inputClasses(Boolean(fieldErrors.email))}
              />
              <p id="email-note" className="mt-1.5 text-xs text-muted-foreground">
                {t("email_note")}
              </p>
            </Field>
          </div>

          <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t pt-5">
            <div aria-live="polite">
              {feedback ? <FeedbackMessage feedback={feedback} /> : null}
            </div>
            <div className="ml-auto flex gap-3">
              <button
                type="button"
                onClick={resetProfile}
                disabled={!isDirty || saving}
                className="inline-flex items-center gap-2 rounded-xl border px-4 py-2.5 text-sm font-medium transition hover:bg-muted disabled:cursor-not-allowed disabled:opacity-45"
              >
                <RotateCcw size={15} />
                {t("reset")}
              </button>
              <button
                type="submit"
                disabled={!canSave}
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-45"
              >
                {saving ? <LoaderCircle className="animate-spin" size={16} /> : <Save size={16} />}
                {saving ? t("saving") : t("save")}
              </button>
            </div>
          </div>
        </Section>
      </form>

      <div className={showPasswordForm ? "xl:col-span-2" : undefined}>
      <Section icon={<ShieldCheck size={20} />} title={t("security_title")}>
        {!showPasswordForm ? (
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="font-medium">{t("password_title")}</p>
              <p className="mt-1 text-sm text-muted-foreground">{t("password_note")}</p>
            </div>
            <button
              type="button"
              onClick={() => setShowPasswordForm(true)}
              className="inline-flex items-center gap-2 rounded-xl border px-4 py-2.5 text-sm font-semibold transition hover:border-primary/50 hover:bg-primary/5"
            >
              <KeyRound size={16} />
              {t("change_password")}
            </button>
          </div>
        ) : (
          <form className="space-y-5" onSubmit={(event) => void changePassword(event)}>
            <div className="grid gap-4 md:grid-cols-3">
              <PasswordField
                id="current-password"
                label={t("current_password")}
                autoComplete="current-password"
                value={currentPassword}
                onChange={setCurrentPassword}
              />
              <PasswordField
                id="new-password"
                label={t("new_password")}
                autoComplete="new-password"
                value={newPassword}
                onChange={setNewPassword}
              />
              <PasswordField
                id="confirm-password"
                label={t("confirm_password")}
                autoComplete="new-password"
                value={passwordConfirmation}
                onChange={setPasswordConfirmation}
              />
            </div>
            {currentPassword || newPassword || passwordConfirmation ? <PasswordChecklist checks={passwordChecks} /> : null}
            {passwordError ? (
              <p className="flex items-center gap-2 text-sm text-destructive" role="alert">
                <AlertCircle size={16} /> {passwordError}
              </p>
            ) : null}
            <div className="flex justify-end gap-3 border-t pt-5">
              <button
                type="button"
                onClick={closePasswordForm}
                disabled={changingPassword}
                className="rounded-xl border px-4 py-2.5 text-sm font-medium transition hover:bg-muted disabled:opacity-45"
              >
                {t("cancel")}
              </button>
              <button
                type="submit"
                disabled={!canUpdatePassword}
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-45"
              >
                {changingPassword ? <LoaderCircle className="animate-spin" size={16} /> : null}
                {changingPassword ? t("changing_password") : t("update_password")}
              </button>
            </div>
          </form>
        )}
      </Section>
      </div>
      </div>

      <Section icon={<KeyRound size={20} />} title={t("account_title")}>
        <dl className="grid gap-5 md:grid-cols-2">
          <div>
            <dt className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              {t("user_id")}
            </dt>
            <dd className="mt-2 break-all font-mono text-sm">{profile.data.id}</dd>
          </div>
          <div>
            <dt className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              {t("created_at")}
            </dt>
            <dd className="mt-2 text-sm font-medium">{createdAt}</dd>
          </div>
        </dl>
      </Section>
    </div>
  );
}

function ProfileAvatar({ name, large = false }: { name: string; large?: boolean }) {
  const palette = ["bg-orange-500", "bg-amber-500", "bg-rose-500", "bg-violet-500", "bg-sky-500"];
  const index = [...name].reduce((sum, character) => sum + character.charCodeAt(0), 0) % palette.length;
  return <span className={`flex shrink-0 items-center justify-center rounded-2xl font-bold text-white shadow-[0_10px_24px_rgba(244,93,18,0.2)] ${large ? "size-16 text-xl" : "size-9 text-sm"} ${palette[index]}`}>{name.trim().charAt(0).toUpperCase() || "A"}</span>;
}

function PasswordChecklist({ checks }: { checks: ReadonlyArray<{ label: string; state: boolean | "pending" }> }) {
  return <ul className="grid gap-2 sm:grid-cols-3" aria-live="polite">{checks.map((check) => <li key={check.label} className={`flex min-h-12 items-center gap-2 rounded-xl border px-3 text-xs font-medium ${check.state === true ? "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300" : check.state === false ? "border-destructive/25 bg-destructive/5 text-destructive" : "border-border bg-muted/35 text-muted-foreground"}`}>{check.state === true ? <CheckCircle2 size={16} className="shrink-0" /> : <AlertCircle size={16} className="shrink-0" />} <span>{check.label}</span></li>)}</ul>;
}

function Section({ icon, title, children }: { icon: ReactNode; title: string; children: ReactNode }) {
  return (
    <section className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
      <h2 className="mb-6 flex items-center gap-2 text-lg font-semibold text-foreground">
        <span className="text-primary">{icon}</span>
        {title}
      </h2>
      {children}
    </section>
  );
}

function Field({
  label,
  error,
  id,
  children,
}: {
  label: string;
  error?: string;
  id: string;
  children: ReactNode;
}) {
  return (
    <div>
      <label className="mb-2 block text-sm font-medium" htmlFor={id.replace("-error", "")}>
        {label}
      </label>
      {children}
      {error ? (
        <p id={id} className="mt-1.5 text-xs text-destructive" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}

function PasswordField({
  id,
  label,
  autoComplete,
  value,
  onChange,
}: {
  id: string;
  label: string;
  autoComplete: "current-password" | "new-password";
  value: string;
  onChange: (value: string) => void;
}) {
  return (
    <div>
      <label className="mb-2 block text-sm font-medium" htmlFor={id}>
        {label}
      </label>
      <input
        id={id}
        type="password"
        autoComplete={autoComplete}
        maxLength={1024}
        required
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className={inputClasses(false)}
      />
    </div>
  );
}

function FeedbackMessage({ feedback }: { feedback: Feedback }) {
  return (
    <p
      className={`flex items-center gap-2 text-sm ${
        feedback.type === "success" ? "text-emerald-600 dark:text-emerald-400" : "text-destructive"
      }`}
      role={feedback.type === "error" ? "alert" : "status"}
    >
      {feedback.type === "success" ? <CheckCircle2 size={16} /> : <AlertCircle size={16} />}
      {feedback.text}
    </p>
  );
}

function inputClasses(invalid: boolean): string {
  return `w-full rounded-xl border bg-background px-3.5 py-2.5 text-sm transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20 ${
    invalid ? "border-destructive" : "border-input focus-visible:border-primary"
  }`;
}

function isValidEmail(value: string): boolean {
  return value.length > 0 && value.length <= 320 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

function validationFields(reason: unknown): Set<ProfileField> {
  const fields = new Set<ProfileField>();
  if (!(reason instanceof ApiError) || !Array.isArray(reason.detail)) return fields;
  for (const entry of reason.detail) {
    if (!entry || typeof entry !== "object") continue;
    const location = (entry as { loc?: unknown }).loc;
    if (!Array.isArray(location)) continue;
    if (location.includes("username")) fields.add("username");
    if (location.includes("email")) fields.add("email");
  }
  return fields;
}
