import { reportRequests, trackedProject } from "@/lib/mock-project";
import { getTranslations } from "next-intl/server";

export default async function ProjectReportRequestPage() {
  const tReports = await getTranslations("reports_center");
  const tData = await getTranslations("thws_data");

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-background p-6">
        <h2 className="text-2xl font-semibold text-foreground">{tReports("project_request_title")}</h2>
        <p className="mt-2 max-w-2xl text-sm text-muted-foreground">
          {tReports("project_request_subtitle")}
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h3 className="text-lg font-semibold text-foreground">{tReports("new_request_title")}</h3>
          <div className="mt-6 grid gap-4">
            <div className="rounded-2xl border border-border p-4">
              <p className="text-sm text-muted-foreground">{tReports("report_type")}</p>
              <p className="mt-2 font-medium text-foreground">{tReports("meeting_summary_pdf")}</p>
            </div>
            <div className="rounded-2xl border border-border p-4">
              <p className="text-sm text-muted-foreground">{tReports("target_recipient")}</p>
              <p className="mt-2 font-medium text-foreground">{trackedProject.reportContact}</p>
            </div>
            <div className="rounded-2xl border border-border p-4">
              <p className="text-sm text-muted-foreground">{tReports("content_label")}</p>
              <p className="mt-2 text-sm text-foreground">{tReports("project_request_note")}</p>
            </div>
          </div>
          <button className="mt-6 rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90">
            {tReports("project_request_cta")}
          </button>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h3 className="text-lg font-semibold text-foreground">{tReports("existing_requests_title")}</h3>
          <div className="mt-6 space-y-4">
            {reportRequests.map((request) => (
              <div key={request.id} className="rounded-2xl bg-muted p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-foreground">{tData(`reports.${request.id}.title`)}</p>
                  <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
                    {tData(`reports.${request.id}.status`)}
                  </span>
                </div>
                <p className="mt-2 text-sm text-muted-foreground">{tData(`reports.${request.id}.note`)}</p>
                <p className="mt-3 text-xs text-muted-foreground">{tReports("plan_label")}: {tData(`reports.${request.id}.eta`)}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
