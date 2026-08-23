import { redirect } from "next/navigation";

export default async function ProjectReportPage({ params }: { params: Promise<{ id: string; locale: string }> }) {
  const { id, locale } = await params;
  redirect(`/${locale}/recommendations?projectId=${id}`);
}
