"use client";

import { FormEvent, useEffect, useState } from "react";
import { Save } from "lucide-react";
import { useParams } from "next/navigation";

import { updateProject } from "@/api/projects";
import type { ProjectStatus } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";

export default function ProjectSettingsPage() {
  const { id } = useParams<{ id: string }>();
  const analysis = useProjectAnalysis(id);
  const [form, setForm] = useState({ name: "", website_url: "", sitemap_url: "", keywords: "", scan_interval_minutes: "", status: "active" as ProjectStatus });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!analysis.data) return;
    const project = analysis.data.project;
    setForm({ name: project.name, website_url: project.website_url, sitemap_url: project.sitemap_url, keywords: project.keywords.join(", "), scan_interval_minutes: project.scan_interval_minutes?.toString() ?? "", status: project.status });
  }, [analysis.data]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setMessage("");
    try {
      await updateProject(id, { name: form.name, website_url: form.website_url, sitemap_url: form.sitemap_url, keywords: form.keywords.split(",").map((value) => value.trim()).filter(Boolean), scan_interval_minutes: form.scan_interval_minutes ? Number(form.scan_interval_minutes) : null, status: form.status });
      setMessage("Project settings saved.");
      analysis.reload();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Settings could not be saved.");
    } finally {
      setSaving(false);
    }
  }

  if (analysis.isLoading || analysis.error || !analysis.data) return <ResourceState loading={analysis.isLoading} error={analysis.error} onRetry={analysis.reload} />;
  return <form className="mx-auto max-w-3xl space-y-6" onSubmit={submit}>
    <div><h1 className="text-3xl font-bold">Project settings</h1><p className="mt-1 text-muted-foreground">Update persisted project identity and scan settings.</p></div>
    <section className="grid gap-5 border-t pt-6 sm:grid-cols-2">
      <Field label="Project name"><input required value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} /></Field>
      <Field label="Status"><select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value as ProjectStatus })}><option value="active">Active</option><option value="inactive">Inactive</option><option value="archived">Archived</option></select></Field>
      <Field label="Website URL"><input required type="url" value={form.website_url} onChange={(event) => setForm({ ...form, website_url: event.target.value })} /></Field>
      <Field label="Sitemap URL"><input type="url" value={form.sitemap_url} onChange={(event) => setForm({ ...form, sitemap_url: event.target.value })} /></Field>
      <Field label="Keywords (comma separated)"><input value={form.keywords} onChange={(event) => setForm({ ...form, keywords: event.target.value })} /></Field>
      <Field label="Scan interval (minutes)"><input min="0" type="number" value={form.scan_interval_minutes} onChange={(event) => setForm({ ...form, scan_interval_minutes: event.target.value })} /></Field>
    </section>
    {message && <p role="status" className="text-sm text-muted-foreground">{message}</p>}
    <button disabled={saving} className="inline-flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-sm text-primary-foreground disabled:opacity-50" type="submit"><Save size={16} />{saving ? "Saving..." : "Save settings"}</button>
  </form>;
}

function Field({ label, children }: { label: string; children: React.ReactElement<{ className?: string }> }) {
  return <label className="grid gap-2 text-sm font-medium">{label}<span className="[&>input]:w-full [&>input]:rounded-md [&>input]:border [&>input]:bg-background [&>input]:px-3 [&>input]:py-2 [&>select]:w-full [&>select]:rounded-md [&>select]:border [&>select]:bg-background [&>select]:px-3 [&>select]:py-2">{children}</span></label>;
}
