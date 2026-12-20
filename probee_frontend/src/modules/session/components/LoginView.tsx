"use client";

import { ArrowRight } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";
import { resolveHomePath } from "@/core/layout/build-navigation-items";
import { ApiError, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { permissionsInAnyProject } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { BrandMark, Button, PageSkeleton } from "@/shared/ui";
import {
  loginRequest,
  validateLoginForm,
  type LoginFormErrors,
  type LoginFormValues,
} from "../lib";
import { BrandPanel } from "./BrandPanel";
import { LoginField } from "./LoginField";

const IS_MEMORY_MODE = process.env.NEXT_PUBLIC_DATA_SOURCE === "memory";
const NO_ACCESS_MESSAGE = "Tu cuenta no tiene acceso a ninguna sección. Pide permisos a quien administra tu organización.";

export function LoginView() {
  const router = useRouter();
  const { user, isReady, signIn, signOut } = useSession();
  const [values, setValues] = useState<LoginFormValues>({ tenantSlug: "", email: "", password: "" });
  const [errors, setErrors] = useState<LoginFormErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Quien solo tiene permisos en algunos proyectos también entra; el menú se ajusta al proyecto elegido.
  const homePath = user ? resolveHomePath(permissionsInAnyProject(user)) : null;

  useEffect(() => {
    if (homePath)
      router.replace(homePath);
  }, [homePath, router]);

  useEffect(() => {
    if (user && !homePath) {
      signOut();
      setFormError(NO_ACCESS_MESSAGE);
    }
  }, [user, homePath, signOut]);

  if (!isReady || homePath)
    return <PageSkeleton />;

  function updateValue(field: keyof LoginFormValues, value: string) {
    setValues((current) => ({ ...current, [field]: value }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const validationErrors = validateLoginForm(values);
    setErrors(validationErrors);
    setFormError(null);
    if (Object.keys(validationErrors).length > 0)
      return;

    setIsSubmitting(true);
    try {
      const session = await loginRequest(values, IS_MEMORY_MODE);
      signIn(session);
    } catch (error) {
      setFormError(error instanceof ApiError ? error.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="grid min-h-screen bg-canvas bg-workspace-canvas lg:grid-cols-[1.1fr_1fr]">
      <BrandPanel />
      <main className="flex flex-col items-center justify-center gap-8 p-6 md:p-12">
        <BrandMark className="lg:hidden" />
        <form
          onSubmit={handleSubmit}
          noValidate
          className="flex w-full max-w-md animate-rise-in flex-col gap-6 rounded-2xl border border-line/[0.08] bg-surface p-6 shadow-raised md:p-8"
        >
          <header className="flex flex-col gap-1">
            <h1 className="text-2xl font-semibold tracking-tight text-content-strong">
              Ingresa a Probee
            </h1>
            <p className="text-base text-content-muted md:text-sm">
              Usa el identificador de tu organización, tu correo y tu contraseña.
            </p>
          </header>
          <LoginField
            id="tenant-slug"
            label="Organización"
            value={values.tenantSlug}
            onChange={(event) => updateValue("tenantSlug", event.target.value)}
            autoComplete="organization"
            autoCapitalize="none"
            spellCheck={false}
            placeholder="Por ejemplo, demo"
            hint="Es el identificador corto que te entregó tu organización."
            error={errors.tenantSlug}
          />
          <LoginField
            id="email"
            label="Correo"
            type="email"
            inputMode="email"
            value={values.email}
            onChange={(event) => updateValue("email", event.target.value)}
            autoComplete="username"
            autoCapitalize="none"
            placeholder="nombre@empresa.cl"
            error={errors.email}
          />
          <LoginField
            id="password"
            label="Contraseña"
            type="password"
            value={values.password}
            onChange={(event) => updateValue("password", event.target.value)}
            autoComplete="current-password"
            error={errors.password}
          />
          {formError && (
            <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
              {formError}
            </p>
          )}
          <Button type="submit" className="w-full" disabled={isSubmitting}>
            {isSubmitting ? "Ingresando…" : "Ingresar"}
            {!isSubmitting && <ArrowRight className="h-4 w-4" aria-hidden />}
          </Button>
          {IS_MEMORY_MODE && (
            <p className="text-sm text-content-muted">
              Modo de ejemplo: cualquier correo y contraseña sirven.
            </p>
          )}
        </form>
      </main>
    </div>
  );
}
