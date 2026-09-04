"use client";

import { type ReactNode, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, CheckCircle2, LoaderCircle, Save, Settings2, SlidersHorizontal } from "lucide-react";
import { useTranslations } from "next-intl";

import {
  getBenchmarkCluster,
  saveBenchmarkPreset,
  updateBenchmarkCluster,
  updateBenchmarkMemberConfig,
} from "@/api/benchmarks";
import type { BenchmarkClusterMember } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { AppSelect } from "@/components/ui/app-select";
import { useResource } from "@/hooks/use-resource";

type MemberDraft = {
  website_url: string;
  include_path_prefixes: string;
  exclude_path_prefixes: string;
  allowed_hosts: string;
  max_urls: number;
  max_depth: number;
  max_pdfs: number;
};

const DISCIPLINES = ["informatik", "wirtschaftsinformatik", "ecommerce", "it_sicherheit"];

export default function BenchmarkSettingsPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const t = useTranslations("benchmark_settings");
  const cluster = useResource(useCallback(() => getBenchmarkCluster(id), [id]), Boolean(id));
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [discipline, setDiscipline] = useState("informatik");
  const [members, setMembers] = useState<Record<string, MemberDraft>>({});
  const [presetName, setPresetName] = useState("");
  const [saving, setSaving] = useState(false);
  const [savingPreset, setSavingPreset] = useState(false);
  const [notice, setNotice] = useState<{ type: "success" | "error"; text: string } | null>(null);

  useEffect(() => {
    if (!cluster.data) return;
    setName(cluster.data.name);
    setDescription(cluster.data.description || "");
    setDiscipline(cluster.data.discipline);
    setPresetName(cluster.data.name);
    setMembers(Object.fromEntries(cluster.data.members.map((member) => [member.project_id, toDraft(member)])));
  }, [cluster.data]);

  if (cluster.isLoading || cluster.error || !cluster.data) {
    return <ResourceState loading={cluster.isLoading} error={cluster.error} onRetry={cluster.reload} />;
  }

  const clusterData = cluster.data;
  const sourceLabel = clusterData.preset_key
    ? clusterData.preset_key.startsWith("workspace:")
      ? t("workspace_preset")
      : t("system_preset")
    : t("custom");

  function updateMember(projectId: string, field: keyof MemberDraft, value: string | number) {
    setMembers((current) => ({ ...current, [projectId]: { ...current[projectId], [field]: value } }));
  }

  async function saveSettings() {
    setSaving(true);
    setNotice(null);
    try {
      await updateBenchmarkCluster(id, { name: name.trim(), description: description.trim() || null, discipline });
      await Promise.all(clusterData.members.map((member) => updateBenchmarkMemberConfig(id, member.project_id, toPayload(members[member.project_id]))));
      await cluster.reload();
      setNotice({ type: "success", text: t("saved") });
    } catch {
      setNotice({ type: "error", text: t("save_error") });
    } finally {
      setSaving(false);
    }
  }

  async function createSharedPreset() {
    setSavingPreset(true);
    setNotice(null);
    try {
      await saveBenchmarkPreset({
        name: presetName.trim() || name.trim(),
        description: description.trim() || undefined,
        discipline,
        projects: clusterData.members.map((member) => ({
          project_id: member.project_id,
          name: member.name,
          domain: member.domain,
          role: member.role,
          sort_order: member.sort_order,
          ...toPayload(members[member.project_id]),
        })),
      });
      setNotice({ type: "success", text: t("preset_saved") });
    } catch {
      setNotice({ type: "error", text: t("preset_error") });
    } finally {
      setSavingPreset(false);
    }
  }

  return (
    <div className="w-full max-w-full space-y-6 pb-12">
      <header className="flex flex-col gap-5 rounded-3xl border bg-card p-6 shadow-sm md:flex-row md:items-end md:justify-between md:p-8">
        <div>
          <Link href={`/${locale}/benchmarks/${id}`} className="inline-flex items-center gap-2 text-sm font-medium text-muted-foreground transition hover:text-foreground">
            <ArrowLeft size={16} /> {t("back")}
          </Link>
          <p className="mt-5 text-xs font-semibold uppercase tracking-wider text-primary">{sourceLabel}</p>
          <h1 className="mt-1 text-3xl font-bold tracking-tight">{t("title")}</h1>
          <p className="mt-2 max-w-2xl text-sm text-muted-foreground">{t("subtitle")}</p>
        </div>
        <button type="button" disabled={saving || !name.trim()} onClick={() => void saveSettings()} className="inline-flex items-center justify-center gap-2 rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-45">
          {saving ? <LoaderCircle className="animate-spin" size={16} /> : <Save size={16} />}
          {saving ? t("saving") : t("save")}
        </button>
      </header>

      {notice ? <p className={`flex items-center gap-2 rounded-xl border px-4 py-3 text-sm ${notice.type === "success" ? "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300" : "border-destructive/30 bg-destructive/5 text-destructive"}`}><CheckCircle2 size={16} /> {notice.text}</p> : null}

      <section className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <h2 className="flex items-center gap-2 text-lg font-semibold"><Settings2 className="text-primary" size={20} />{t("identity")}</h2>
        <div className="mt-6 grid gap-5 md:grid-cols-2 xl:grid-cols-[minmax(0,1fr)_minmax(16rem,.35fr)]">
          <Field label={t("name")}><input value={name} onChange={(event) => setName(event.target.value)} className={inputClass} /></Field>
          <Field label={t("discipline")}><AppSelect value={discipline} onValueChange={setDiscipline} options={DISCIPLINES.map((item) => ({ value: item, label: t(item) }))} /></Field>
          <div className="md:col-span-2"><Field label={t("description")}><textarea value={description} onChange={(event) => setDescription(event.target.value)} rows={3} className={`${inputClass} resize-y`} /></Field></div>
        </div>
      </section>

      <section className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between"><h2 className="flex items-center gap-2 text-lg font-semibold"><SlidersHorizontal className="text-primary" size={20} />{t("members")}</h2><p className="text-sm text-muted-foreground">{t("scope_note")}</p></div>
        <div className="mt-6 space-y-5">{clusterData.members.map((member) => <MemberScope key={member.project_id} member={member} draft={members[member.project_id]} t={t} onChange={updateMember} />)}</div>
      </section>

      <section className="rounded-3xl border border-primary/20 bg-primary/[0.03] p-6 shadow-sm md:p-8">
        <div className="grid gap-5 md:grid-cols-[minmax(0,1fr)_auto] md:items-end"><div><h2 className="text-lg font-semibold">{t("save_preset")}</h2><p className="mt-1 text-sm text-muted-foreground">{t("preset_note")}</p><div className="mt-4 max-w-xl"><Field label={t("preset_name")}><input value={presetName} onChange={(event) => setPresetName(event.target.value)} className={inputClass} /></Field></div></div><button type="button" disabled={savingPreset || !presetName.trim()} onClick={() => void createSharedPreset()} className="inline-flex items-center justify-center gap-2 rounded-xl border border-primary/30 bg-background px-5 py-3 text-sm font-semibold text-primary transition hover:bg-primary/5 disabled:cursor-not-allowed disabled:opacity-45">{savingPreset ? <LoaderCircle className="animate-spin" size={16} /> : <Save size={16} />}{savingPreset ? t("saving") : t("save_preset")}</button></div>
      </section>
    </div>
  );
}

function MemberScope({ member, draft, t, onChange }: { member: BenchmarkClusterMember; draft: MemberDraft; t: ReturnType<typeof useTranslations>; onChange: (projectId: string, field: keyof MemberDraft, value: string | number) => void }) {
  if (!draft) return null;
  return <article className="rounded-2xl border bg-background p-5"><div className="mb-5"><p className="font-semibold">{member.name}</p><p className="mt-1 text-sm text-muted-foreground">{member.domain} · {member.role}</p></div><div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3"><Field label={t("website")}><input type="url" value={draft.website_url} onChange={(event) => onChange(member.project_id, "website_url", event.target.value)} className={inputClass} /></Field><Field label={t("allowed_hosts")}><input value={draft.allowed_hosts} onChange={(event) => onChange(member.project_id, "allowed_hosts", event.target.value)} className={inputClass} /></Field><Field label={t("include_paths")}><input value={draft.include_path_prefixes} onChange={(event) => onChange(member.project_id, "include_path_prefixes", event.target.value)} className={inputClass} /></Field><Field label={t("exclude_paths")}><input value={draft.exclude_path_prefixes} onChange={(event) => onChange(member.project_id, "exclude_path_prefixes", event.target.value)} className={inputClass} /></Field><NumberField label={t("url_limit")} value={draft.max_urls} onChange={(value) => onChange(member.project_id, "max_urls", value)} /><NumberField label={t("depth")} value={draft.max_depth} onChange={(value) => onChange(member.project_id, "max_depth", value)} /><NumberField label={t("pdf_limit")} value={draft.max_pdfs} onChange={(value) => onChange(member.project_id, "max_pdfs", value)} /></div></article>;
}

function Field({ label, children }: { label: string; children: ReactNode }) { return <label className="block text-sm font-medium"><span className="mb-2 block">{label}</span>{children}</label>; }
function NumberField({ label, value, onChange }: { label: string; value: number; onChange: (value: number) => void }) { return <Field label={label}><input type="number" min={0} value={value} onChange={(event) => onChange(Number(event.target.value))} className={inputClass} /></Field>; }
function toDraft(member: BenchmarkClusterMember): MemberDraft { return { website_url: member.website_url, include_path_prefixes: member.include_path_prefixes?.join(", ") || "/", exclude_path_prefixes: member.exclude_path_prefixes?.join(", ") || "", allowed_hosts: member.allowed_hosts?.join(", ") || member.domain, max_urls: member.max_urls || 25, max_depth: member.max_depth || 3, max_pdfs: member.max_pdfs || 5 }; }
function toPayload(draft: MemberDraft) { const list = (value: string) => value.split(",").map((item) => item.trim()).filter(Boolean); return { website_url: draft.website_url.trim(), include_path_prefixes: list(draft.include_path_prefixes), exclude_path_prefixes: list(draft.exclude_path_prefixes), allowed_hosts: list(draft.allowed_hosts), max_urls: draft.max_urls, max_depth: draft.max_depth, max_pdfs: draft.max_pdfs }; }
const inputClass = "w-full rounded-xl border bg-background px-3.5 py-2.5 text-sm outline-none transition placeholder:text-muted-foreground focus:border-primary focus:ring-2 focus:ring-primary/15";
