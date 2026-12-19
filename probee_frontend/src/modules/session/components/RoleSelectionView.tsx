"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import {
  ROLE_DESCRIPTIONS,
  ROLE_HOME_PATHS,
  ROLE_LABELS,
  ROLES,
} from "@/shared/lib/constants";
import { useSession } from "@/shared/lib/session";
import { Button, LoadingState } from "@/shared/ui";
import type { Role } from "@/types";

import { validateActorName } from "../lib";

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
    return <LoadingState />;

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
    <main className="mx-auto flex min-h-screen w-full max-w-md flex-col justify-center gap-8 p-6">
      <header className="flex flex-col gap-2">
        <h1 className="text-2xl font-semibold text-gray-900">Probee</h1>
        <p className="text-base text-gray-700">
          Verifica el avance de la obra con fotos y decide con evidencia.
        </p>
      </header>

      <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-6">
        <div className="flex flex-col gap-2">
          <label htmlFor="actor-name" className="text-base font-medium text-gray-900">
            Tu nombre
          </label>

          <input
            id="actor-name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            autoComplete="given-name"
            aria-invalid={nameError !== null}
            aria-describedby={nameError ? "actor-name-error" : undefined}
            className="min-h-12 rounded-lg border border-gray-400 px-4 text-base"
          />

          {nameError && (
            <p id="actor-name-error" role="alert" className="text-base text-red-900">
              {nameError}
            </p>
          )}
        </div>

        <fieldset className="flex flex-col gap-3">
          <legend className="mb-1 text-base font-medium text-gray-900">
            Elige tu rol
          </legend>

          {ROLES.map((roleOption) => (
            <label
              key={roleOption}
              className="flex min-h-12 cursor-pointer items-start gap-3 rounded-lg border border-gray-300 p-4 has-[:checked]:border-blue-700 has-[:checked]:bg-blue-50"
            >
              <input
                type="radio"
                name="role"
                value={roleOption}
                checked={role === roleOption}
                onChange={() => setRole(roleOption)}
                className="mt-1 h-5 w-5"
              />

              <span className="flex flex-col">
                <span className="text-base font-medium text-gray-900">
                  {ROLE_LABELS[roleOption]}
                </span>
                <span className="text-base text-gray-700">
                  {ROLE_DESCRIPTIONS[roleOption]}
                </span>
              </span>
            </label>
          ))}
        </fieldset>

        <Button type="submit">Continuar</Button>
      </form>
    </main>
  );
}
