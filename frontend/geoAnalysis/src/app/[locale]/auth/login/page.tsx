import { LoginForm } from "@/components/ui/login-form";
import { SmokeyBackground } from "@/components/ui/login-form";
import { getDictionary } from "@/lib/get-dictionary";
import { LoginControls } from "@/components/ui/login-controls";

export default async function LoginPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  const dict = await getDictionary(locale);

  return (
    <main className="relative w-screen h-screen bg-background overflow-hidden flex items-center justify-center p-4">
      {/* Interactive Smokey Background */}
      <SmokeyBackground 
        className="absolute inset-0 z-0" 
        color="#3D9A8B"
      />

      {/* Floating Controls (Theme & Language) */}
      <div className="absolute top-8 right-8 z-50">
        <LoginControls locale={locale} dict={dict.sidebar} />
      </div>
      
      <div className="relative z-10 w-full max-w-sm animate-in fade-in zoom-in duration-700">
        <LoginForm dict={dict.auth} locale={locale} />
      </div>
    </main>
  );
}
