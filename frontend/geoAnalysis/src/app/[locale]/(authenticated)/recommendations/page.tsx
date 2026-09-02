import { redirect } from "next/navigation";

export default async function LegacyReportsRedirect({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ projectId?: string }>;
}) {
  const [{ locale }, { projectId }] = await Promise.all([params, searchParams]);
  redirect(projectId ? `/${locale}/projects/${projectId}/recommendations` : `/${locale}/projects`);
}
