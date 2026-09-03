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
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [savedUsername, setSavedUsername] = useState("");
  const [savedEmail, setSavedEmail] = useState("");
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Partial<Record<ProfileField, string>>>({});
  const [showPasswordForm, setShowPasswordForm] = useState(false);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [passwordConfirmation, setPasswordConfirmation] = useState("");
  const [changingPassword, setChangingPassword] = useState(false);
  const [passwordError, setPasswordError] = useState("");

  useEffect(() => {
    if (!profile.data) return;
    const nextEmail = profile.data.email ?? "";
    setUsername(profile.data.username);
    setEmail(nextEmail);
    setSavedUsername(profile.data.username);
    setSavedEmail(nextEmail);
  }, [profile.data]);

  const normalizedUsername = username.trim();
  const normalizedEmail = email.trim().toLocaleLowerCase();
  const usernameDirty = normalizedUsername !== savedUsername;
  const emailDirty = normalizedEmail !== savedEmail;
  const isDirty = usernameDirty || emailDirty;
  const usernameValid = normalizedUsername.length > 0 && normalizedUsername.length <= 100;
  const emailValid = !emailDirty || isValidEmail(normalizedEmail);
  const canSave = isDirty && usernameValid && emailValid && !saving;

  const createdAt = useMemo(() => {
    if (!profile.data) return "";
    return new Intl.DateTimeFormat(locale === "de" ? "de-DE" : "en-GB", {
      dateStyle: "long",
      timeStyle: "short",
    }).format(new Date(profile.data.created_at));
  }, [locale, profile.data]);

  function resetProfile() {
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

    setSaving(true);
    setFeedback(null);
    try {
      const updated = await updateCurrentProfile(values);
      const updatedEmail = updated.email ?? "";
      setUsername(updated.username);
      setEmail(updatedEmail);
      setSavedUsername(updated.username);
      setSavedEmail(updatedEmail);
      setFieldErrors({});
      setFeedback({ type: "success", text: t("saved_success") });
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
    setShowPasswordForm(false);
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
    <div className="mx-auto w-full max-w-5xl space-y-6 md:space-y-8">
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <p className="text-xs font-semibold uppercase tracking-wider text-primary">
          {t("eyebrow")}
        </p>
        <h1 className="mt-1 text-2xl font-bold tracking-tight md:text-3xl">{t("title")}</h1>
        <p className="mt-1.5 text-sm text-muted-foreground">{t("subtitle")}</p>
      </header>

      <form className="space-y-5" onSubmit={(event) => void saveProfile(event)} noValidate>
        <Section icon={<UserRound size={20} />} title={t("personal_title")}>
          <div className="grid gap-5 md:grid-cols-2">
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
            <div className="grid gap-5 md:grid-cols-3">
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
                disabled={
                  changingPassword || !currentPassword || !newPassword || !passwordConfirmation
                }
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-45"
              >
                {changingPassword ? <LoaderCircle className="animate-spin" size={16} /> : null}
                {changingPassword ? t("changing_password") : t("update_password")}
              </button>
            </div>
          </form>
        )}
      </Section>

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
