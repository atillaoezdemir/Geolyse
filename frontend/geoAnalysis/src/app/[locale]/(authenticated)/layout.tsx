import Sidebar from "@/components/ui/sidebar-component";
import { AuthGuard } from "@/components/auth-guard";
import { CopilotProvider } from "@/components/copilot";

export default async function AuthenticatedLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;

  return (
    <AuthGuard locale={locale}>
      <CopilotProvider>
        <div className="flex h-screen w-full overflow-hidden bg-background">
          <Sidebar locale={locale} />
          <main className="relative m-2 flex-1 overflow-y-auto rounded-2xl border border-border bg-card shadow-[0_18px_50px_rgba(15,23,42,0.12)] md:m-4 md:rounded-3xl dark:shadow-[0_18px_50px_rgba(0,0,0,0.28)]">
            <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,rgba(15,23,42,0.02),transparent_18rem)]" />
            <div className="relative z-10 p-5 md:p-8">{children}</div>
          </main>
        </div>
      </CopilotProvider>
    </AuthGuard>
  );
}
