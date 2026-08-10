import { RegisterForm } from "@/components/ui/register-form";
import { SmokeyBackground } from "@/components/ui/login-form";
import { getDictionary } from "@/lib/get-dictionary";
import { LoginControls } from "@/components/ui/login-controls";

export default async function RegisterPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  const dict = await getDictionary(locale);

  return (
    <main className="relative w-screen min-h-screen bg-background overflow-x-hidden flex items-center justify-center p-6 py-20">
      {/* Interactive Smokey Background */}
      <SmokeyBackground 
        className="fixed inset-0 z-0" 
        color="#63C2D2" // A bit more cyan for variety
      />

      {/* Floating Controls (Theme & Language) */}
      <div className="absolute top-8 right-8 z-50">
        <LoginControls locale={locale} dict={dict.sidebar} />
      </div>
      
      <div className="relative z-10 w-full max-w-xl animate-in fade-in zoom-in duration-700">
        <RegisterForm dict={dict.auth} locale={locale} />
      </div>
    </main>
  );
}
