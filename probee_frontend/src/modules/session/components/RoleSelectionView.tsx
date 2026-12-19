"use client";

import { ArrowRight, Camera, ClipboardCheck, Eye, type LucideIcon } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import {
  ROLE_DESCRIPTIONS,
  ROLE_HOME_PATHS,
  ROLE_LABELS,
  ROLES,
} from "@/shared/lib/constants";
import { useSession } from "@/shared/lib/session";
import { BrandMark, Button, PageSkeleton } from "@/shared/ui";
import type { Role } from "@/types";

import { validateActorName } from "../lib";
import { BrandPanel } from "./BrandPanel";
import { RoleOptionCard } from "./RoleOptionCard";

const ROLE_ICONS: Record<Role, LucideIcon> = {
  auditor: Camera,
  revisor: ClipboardCheck,
  mandante: Eye,
};

export function RoleSelectionView() {
  const router = useRouter();
  const { actor, isReady, signIn } = useSession();
  const [name, setName] = useState("");
  const [role, setRole] = useState<Role>("auditor");
  const [nameError, setNameError] = useState<string | null>(null);

  useEffect(() => {
    if (actor)
      router.replace(ROLE_HOME_PATHS[actor.role]);
  }, [actor, router]);

  if (!isReady || actor)
    return <PageSkeleton />;

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const validationError = validateActorName(name);

    setNameError(validationError);

    if (validationError)
      return;

    signIn({ role, name: name.trim() });
    router.replace(ROLE_HOME_PATHS[role]);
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
              Ingresa a la demo
            </h1>
            <p className="text-base text-content-muted md:text-sm">
              Elige un rol y tu nombre. No necesitas contraseña.
            </p>
          </header>

          <div className="flex flex-col gap-2">
            <label htmlFor="actor-name" className="text-sm font-medium text-content-strong">
              Tu nombre
            </label>

            <input
              id="actor-name"
              value={name}
              onChange={(event) => setName(event.target.value)}
              autoComplete="given-name"
              placeholder="Por ejemplo, Daniela"
              aria-invalid={nameError !== null}
              aria-describedby={nameError ? "actor-name-error" : undefined}
              className="min-h-12 rounded-xl border border-line/20 bg-surface px-4 text-base text-content-strong shadow-button placeholder:text-content-faint hover:border-line/30 aria-[invalid=true]:border-red-500 md:min-h-11 md:text-sm"
            />

            {nameError && (
              <p id="actor-name-error" role="alert" className="text-sm text-red-700">
                {nameError}
              </p>
            )}
          </div>

          <fieldset className="flex flex-col gap-2.5">
            <legend className="mb-1 text-sm font-medium text-content-strong">Tu rol</legend>

            {ROLES.map((roleOption) => (
              <RoleOptionCard
                key={roleOption}
                role={roleOption}
                label={ROLE_LABELS[roleOption]}
                description={ROLE_DESCRIPTIONS[roleOption]}
                icon={ROLE_ICONS[roleOption]}
                isSelected={role === roleOption}
                onSelect={setRole}
              />
            ))}
          </fieldset>

          <Button type="submit" className="w-full">
            Continuar
            <ArrowRight className="h-4 w-4" aria-hidden />
          </Button>
        </form>
      </main>
    </div>
  );
}
