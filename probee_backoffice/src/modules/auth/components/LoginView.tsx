"use client";

import { ArrowRight, ShieldCheck } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";
import { useSession } from "@/core/session";
import { ApiError, loginPlatformAdmin, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { BrandMark, Button, Field, FormError } from "@/shared/ui";

export function LoginView() {
  const router = useRouter();
  const { session, isReady, signIn } = useSession();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (session)
      router.replace("/tenants");
  }, [session, router]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!email.trim() || !password) {
      setError("Escribe tu correo y tu contraseña.");
      return;
    }

    setIsSubmitting(true);
    setError(null);
    try {
      const response = await loginPlatformAdmin(email, password);
      signIn({
        accessToken: response.accessToken,
        expiresAt: Date.now() + response.expiresIn * 1_000,
        admin: response.admin,
      });
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSubmitting(false);
    }
  }

  if (!isReady || session)
    return null;

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-8 bg-canvas bg-workspace-canvas p-6">
      <div className="flex flex-col items-center gap-3">
        <BrandMark />
        <span className="inline-flex items-center gap-1.5 rounded-full bg-space-900 px-3 py-1 text-xs font-semibold text-frost-100">
          <ShieldCheck className="h-3.5 w-3.5" aria-hidden />
          Backoffice de plataforma
        </span>
      </div>
      <form
        onSubmit={handleSubmit}
        noValidate
        className="flex w-full max-w-sm animate-rise-in flex-col gap-5 rounded-2xl border border-line/[0.08] bg-surface p-6 shadow-raised md:p-8"
      >
        <header className="flex flex-col gap-1">
          <h1 className="text-xl font-semibold tracking-tight text-content-strong">Ingreso de administración</h1>
          <p className="text-sm text-content-muted">
            Solo para el equipo que administra Probee. Las personas de cada organización ingresan en su propia app.
          </p>
        </header>
        <Field id="email" label="Correo" type="email" autoComplete="username" value={email} onChange={(event) => setEmail(event.target.value)} />
        <Field id="password" label="Contraseña" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} />
        <FormError message={error} />
        <Button type="submit" disabled={isSubmitting} className="w-full">
          {isSubmitting ? "Ingresando…" : "Ingresar"}
          {!isSubmitting && <ArrowRight className="h-4 w-4" aria-hidden />}
        </Button>
      </form>
    </main>
  );
}
