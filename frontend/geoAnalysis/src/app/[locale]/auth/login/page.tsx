import { LoginForm } from "@/components/ui/login-form";
import { SmokeyBackground } from "@/components/ui/login-form";
import { getDictionary } from "@/lib/get-dictionary";
import { LoginControls } from "@/components/ui/login-controls";

export default async function LoginPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  const dict = await getDictionary(locale);

  return (
    <main className="relative w-screen h-screen bg-background overflow-hidden flex items-center justify-center p-4">
      <SmokeyBackground 
        className="absolute inset-0 z-0" 
        color="#f26422"
      />

      <div className="absolute top-8 right-8 z-50">
        <LoginControls locale={locale} dict={dict.sidebar} />
      </div>
      
      <div className="relative z-10 w-full max-w-sm animate-in fade-in zoom-in duration-700">
        <div className="mb-6 text-center text-primary-foreground"><p className="text-2xl font-semibold tracking-tight">GEOlyse</p><p className="mt-1 text-sm text-primary-foreground/75">University content intelligence</p></div>
        <LoginForm dict={dict.auth} locale={locale} />
      </div>
    </main>
  );
}
