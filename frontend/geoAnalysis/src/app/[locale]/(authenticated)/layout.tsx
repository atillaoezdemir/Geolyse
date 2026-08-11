import Sidebar from "@/components/ui/sidebar-component";
import { AuthGuard } from "@/components/auth-guard";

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
      <div className="flex h-screen w-full bg-background overflow-hidden">
        <Sidebar locale={locale} />
        <main className="relative m-4 flex-1 overflow-y-auto rounded-3xl border border-border bg-card shadow-sm">
          <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,rgba(15,23,42,0.02),transparent_18rem)]" />
          <div className="relative z-10 p-8">{children}</div>
        </main>
      </div>
    </AuthGuard>
  );
}
