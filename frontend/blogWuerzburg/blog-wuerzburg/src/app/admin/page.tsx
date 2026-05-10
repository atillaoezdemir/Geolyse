import Link from "next/link";
import { ArrowLeft, PenSquare, ShieldCheck } from "lucide-react";

import { Button, buttonVariants } from "@/components/ui/button";

export default function AdminPage() {
  return (
    <main className="min-h-screen bg-[linear-gradient(160deg,#1d140d_0%,#2c1f14_45%,#5c3a1e_100%)] px-4 py-10 text-[#f8efe2] md:px-6">
      <div className="mx-auto max-w-6xl">
        <Link
          href="/"
          className={buttonVariants({
            variant: "ghost",
            className:
              "mb-8 rounded-full px-0 text-[#f2d6b0] hover:bg-transparent hover:text-white",
          })}
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Zur Startseite
        </Link>

        <div className="grid gap-8 lg:grid-cols-[0.95fr_1.05fr]">
          <section className="rounded-[2rem] border border-white/10 bg-white/5 p-8 backdrop-blur">
            <p className="text-xs uppercase tracking-[0.35em] text-[#dcb98c]">
              Admin Login
            </p>
            <h1 className="mt-4 text-4xl font-semibold leading-tight">
              Sicherer Zugang zur Verwaltung des Wuerzburg Blogs
            </h1>
            <p className="mt-4 max-w-lg text-sm leading-7 text-[#f3e2ca]">
              Diese Seite dient als Grundlage fuer den spaeteren Zugang zur
              Redaktion, zu Kategorien und zu neuen Veroeffentlichungen.
            </p>

            <div className="mt-8 grid gap-4 md:grid-cols-2">
              <div className="rounded-[1.5rem] border border-white/10 bg-black/10 p-5">
                <ShieldCheck className="h-6 w-6 text-[#f2d6b0]" />
                <h2 className="mt-4 text-lg font-semibold">
                  Rollen koennen spaeter getrennt werden
                </h2>
                <p className="mt-2 text-sm leading-7 text-[#ead8bf]">
                  Redaktion, Autorinnen, Autoren und Verwaltung lassen sich hier
                  spaeter getrennt organisieren.
                </p>
              </div>
              <div className="rounded-[1.5rem] border border-white/10 bg-black/10 p-5">
                <PenSquare className="h-6 w-6 text-[#f2d6b0]" />
                <h2 className="mt-4 text-lg font-semibold">
                  Bereich fuer neue Blogbeitraege
                </h2>
                <p className="mt-2 text-sm leading-7 text-[#ead8bf]">
                  Im naechsten Schritt binden wir hier Beitragserstellung,
                  Entwuerfe und Veroeffentlichung an.
                </p>
              </div>
            </div>
          </section>

          <section className="rounded-[2rem] bg-[#f8efe2] p-8 text-[#1d140d] shadow-[0_30px_90px_-40px_rgba(0,0,0,0.55)]">
            <div className="mb-6">
              <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
                Anmeldung
              </p>
              <h2 className="mt-3 text-3xl font-semibold">
                In die Redaktion einloggen
              </h2>
            </div>

            <form className="grid gap-4">
              <label className="grid gap-2 text-sm font-medium">
                E-Mail
                <input
                  type="email"
                  placeholder="redaktion@wuerzburgblog.de"
                  className="h-12 rounded-2xl border border-[#c9a97d] bg-white px-4 outline-none transition focus:border-[#8b5e34]"
                />
              </label>

              <label className="grid gap-2 text-sm font-medium">
                Passwort
                <input
                  type="password"
                  placeholder="********"
                  className="h-12 rounded-2xl border border-[#c9a97d] bg-white px-4 outline-none transition focus:border-[#8b5e34]"
                />
              </label>

              <div className="mt-2 flex flex-col gap-3 sm:flex-row">
                <Button className="h-12 rounded-full bg-[#1d140d] px-6 text-[#f8efe2] hover:bg-[#402b1a]">
                  Einloggen
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  className="h-12 rounded-full border-[#8b5e34] bg-transparent px-6 text-[#8b5e34] hover:bg-[#8b5e34] hover:text-white"
                >
                  Demo Zugang anfragen
                </Button>
              </div>
            </form>

            <div className="mt-8 rounded-[1.5rem] border border-[#d8b88d]/70 bg-white p-5">
              <p className="text-xs uppercase tracking-[0.3em] text-[#8b5e34]">
                Naechster Ausbauschritt
              </p>
              <p className="mt-3 text-sm leading-7 text-[#5b4533]">
                Nach dem Login bauen wir hier Formulare fuer neue Beitraege,
                Kategorien, Status und spaetere Freigaben ein.
              </p>
            </div>
          </section>
        </div>
      </div>
    </main>
  );
}
