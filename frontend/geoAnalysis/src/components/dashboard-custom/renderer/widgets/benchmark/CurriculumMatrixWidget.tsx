"use client";

import React from "react";
import {
  Briefcase,
  Building2,
  CheckCircle2,
  GraduationCap,
  LoaderCircle,
  Pencil,
  Timer,
} from "lucide-react";
import { BenchmarkContextData } from "../../../types";
import type { CurriculumProgramComparison } from "@/api/types";
import { cn } from "@/lib/utils";

export function CurriculumMatrixWidget({ context }: { context: BenchmarkContextData }) {
  const {
    curriculumData,
    loadingCurriculum,
    activeDiscipline,
    locale,
    onOpenEditSignal,
  } = context;

  const isDe = locale === "de";
  const matrixMembers: CurriculumProgramComparison[] = curriculumData?.all_members || [];

  const disciplineLabels: Record<string, string> = {
    informatik: "💻 Informatik", wirtschaftsinformatik: "📊 Wirtschaftsinformatik",
    ecommerce: "🛒 E-Commerce", it_sicherheit: "🛡️ IT-Sicherheit",
  };

  return (
    <section className="rounded-3xl border bg-card p-5 shadow-xs space-y-4 h-full flex flex-col">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-b pb-3">
        <div>
          <div className="flex items-center gap-2">
            <span className="rounded-lg bg-primary/10 p-1.5 text-primary">
              <GraduationCap size={20} />
            </span>
            <h2 className="text-lg font-bold text-foreground">
              {isDe ? "Studienstruktur & Curriculum-Vergleich" : "Curriculum & Degree Comparison Matrix"}
            </h2>
          </div>
        </div>

        <span className="rounded-xl border bg-muted/40 px-3 py-1.5 text-xs font-semibold text-foreground">
          {disciplineLabels[activeDiscipline] || activeDiscipline}
        </span>
      </div>

      <div className="flex-1 overflow-x-auto">
        {loadingCurriculum ? (
          <div className="py-12 text-center text-xs text-muted-foreground flex items-center justify-center gap-2">
            <LoaderCircle size={16} className="animate-spin text-primary" />
            <span>{isDe ? "Curriculum-Vergleichsdaten werden geladen…" : "Loading curriculum comparison data…"}</span>
          </div>
        ) : matrixMembers.length > 0 ? (
          <table className="w-full text-left text-xs border-collapse min-w-[600px]">
            <thead>
              <tr className="border-b">
                <th className="py-2 px-4 font-bold text-muted-foreground w-1/4 uppercase tracking-wider text-[11px]">
                  {isDe ? "Akademisches Merkmal" : "Academic Attribute"}
                </th>
                {matrixMembers.map((m) => {
                  const isPrimary = m.role === "primary";
                  return (
                    <th
                      key={m.project_id}
                      className={cn(
                        "py-2 px-4 font-bold align-top transition",
                        isPrimary
                          ? "bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 border-x border-emerald-500/30 rounded-t-2xl"
                          : "text-foreground",
                      )}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="space-y-0.5 min-w-0">
                          <div className="flex items-center gap-1">
                            {isPrimary && <span className="text-amber-500">⭐</span>}
                            <span title={m.name} className="font-bold truncate text-xs">{m.name}</span>
                          </div>
                          <span className="text-[10px] font-mono text-muted-foreground block truncate">
                            {m.domain}
                          </span>
                        </div>

                        {onOpenEditSignal && (
                          <button
                            type="button"
                            onClick={() => onOpenEditSignal(m)}
                            className="rounded p-1 text-muted-foreground hover:bg-muted hover:text-foreground transition cursor-pointer"
                            title={isDe ? "Signalwerte bearbeiten" : "Edit signal attributes"}
                          >
                            <Pencil size={12} />
                          </button>
                        )}
                      </div>
                    </th>
                  );
                })}
              </tr>
            </thead>

            <tbody className="divide-y text-xs">
              {/* Degree */}
              <tr className="hover:bg-muted/10">
                <td className="py-3.5 px-4 font-semibold text-foreground flex items-center gap-2">
                  <GraduationCap size={15} className="text-primary shrink-0" />
                  <span>{isDe ? "Abschlussgrad" : "Degree"}</span>
                </td>
                {matrixMembers.map((m) => (
                  <td
                    key={m.project_id}
                    className={cn(
                  "py-2.5 px-4 font-bold",
                      m.role === "primary"
                        ? "bg-emerald-500/[0.04] text-emerald-800 dark:text-emerald-300 border-x border-emerald-500/30"
                        : "text-foreground",
                    )}
                  >
                    <span className="rounded-md bg-muted px-2 py-0.5 text-xs font-bold inline-block">
                      {m.signal.degree}
                    </span>
                  </td>
                ))}
              </tr>

              {/* Semesters & ECTS */}
              <tr className="hover:bg-muted/10">
                <td className="py-3.5 px-4 font-semibold text-foreground flex items-center gap-2">
                  <Timer size={15} className="text-primary shrink-0" />
                  <span>{isDe ? "Regelstudienzeit & ECTS" : "Standard Period & ECTS"}</span>
                </td>
                {matrixMembers.map((m) => (
                  <td
                    key={m.project_id}
                    className={cn(
                  "py-2.5 px-4",
                      m.role === "primary" ? "bg-emerald-500/[0.04] border-x border-emerald-500/30" : "",
                    )}
                  >
                    <strong className="text-foreground">{m.signal.standard_semesters} {isDe ? "Semester" : "Semesters"}</strong>
                    <span className="text-muted-foreground"> ({m.signal.ects} ECTS)</span>
                  </td>
                ))}
              </tr>

              {/* Mandatory Internship */}
              <tr className="hover:bg-muted/10 bg-muted/[0.02]">
                <td className="py-3.5 px-4 font-semibold text-foreground flex items-center gap-2">
                  <Briefcase size={15} className="text-emerald-600 shrink-0" />
                  <span>{isDe ? "Pflicht-Praxissemester" : "Mandatory Internship"}</span>
                </td>
                {matrixMembers.map((m) => (
                  <td
                    key={m.project_id}
                    className={cn(
                  "py-2.5 px-4",
                      m.role === "primary" ? "bg-emerald-500/[0.04] border-x border-emerald-500/30" : "",
                    )}
                  >
                    {m.signal.has_mandatory_internship ? (
                      <div className="space-y-0.5">
                        <span className="rounded bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 font-bold px-1.5 py-0.5 text-[11px] inline-flex items-center gap-1">
                          <CheckCircle2 size={12} />
                          <span>{isDe ? "Integriert" : "Integrated"}</span>
                        </span>
                        <p className="text-[11px] text-muted-foreground leading-snug pt-1">
                          {m.signal.praxissemester_info}
                        </p>
                      </div>
                    ) : (
                      <div className="space-y-0.5">
                        <span className="rounded bg-muted text-muted-foreground font-semibold px-1.5 py-0.5 text-[11px]">
                          {isDe ? "Nicht integriert" : "None"}
                        </span>
                        <p className="text-[11px] text-muted-foreground leading-snug pt-1">
                          {m.signal.praxissemester_info}
                        </p>
                      </div>
                    )}
                  </td>
                ))}
              </tr>

              {/* Vorpraxis */}
              <tr className="hover:bg-muted/10">
                <td className="py-3.5 px-4 font-semibold text-foreground flex items-center gap-2">
                  <Building2 size={15} className="text-primary shrink-0" />
                  <span>{isDe ? "Vorpraxis / Vorpraktikum" : "Pre-Study Internship"}</span>
                </td>
                {matrixMembers.map((m) => (
                  <td
                    key={m.project_id}
                    className={cn(
                  "py-2.5 px-4 text-muted-foreground",
                      m.role === "primary"
                        ? "bg-emerald-500/[0.04] border-x border-emerald-500/30 font-medium text-foreground"
                        : "",
                    )}
                  >
                    {m.signal.vorpraxis_info || "—"}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        ) : (
          <div className="py-12 text-center text-xs text-muted-foreground">
            {isDe
              ? "Vergleichsdaten sind für diese Disziplin nicht verfügbar."
              : "No comparison data available for this discipline."}
          </div>
        )}
      </div>
    </section>
  );
}
