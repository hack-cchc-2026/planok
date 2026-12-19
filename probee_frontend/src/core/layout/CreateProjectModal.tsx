"use client";

import { Loader2 } from "lucide-react";
import { useState, type FormEvent } from "react";

import { Button, Modal } from "@/shared/ui";
import type { ProjectDraft, ProjectSummary } from "@/types";

export const PROJECT_NAME_MAX_LENGTH = 200;

interface CreateProjectModalProps {
  isOpen: boolean;
  canActivate: boolean;
  onClose: () => void;
  onCreate: (draft: ProjectDraft) => Promise<ProjectSummary>;
}

export function CreateProjectModal({ isOpen, canActivate, onClose, onCreate }: CreateProjectModalProps) {
  const [name, setName] = useState("");
  const [activate, setActivate] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const trimmedName = name.trim();

  function close() {
    if (isSaving)
      return;

    setName("");
    setError(null);
    onClose();
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!trimmedName || isSaving)
      return;

    setIsSaving(true);
    setError(null);

    try {
      await onCreate({ name: trimmedName, activate: canActivate && activate });
      setName("");
      onClose();
    }
    catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "No se pudo crear el proyecto.");
    }
    finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal
      isOpen={isOpen}
      title="Nuevo proyecto"
      description="Cada proyecto tiene sus propios recintos, partidas, evidencias, panel e informe."
      onClose={close}
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <div className="flex flex-col gap-2">
          <label htmlFor="project-name" className="text-sm font-semibold text-content-strong">
            Nombre del proyecto
          </label>
          <input
            id="project-name"
            value={name}
            maxLength={PROJECT_NAME_MAX_LENGTH}
            required
            autoFocus
            disabled={isSaving}
            placeholder="Por ejemplo, Teatro Norte"
            onChange={(event) => setName(event.target.value)}
            className="h-11 w-full rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm"
          />
        </div>

        {canActivate
          ? (
              <label className="flex items-start gap-3 text-sm text-content">
                <input
                  type="checkbox"
                  checked={activate}
                  disabled={isSaving}
                  onChange={(event) => setActivate(event.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-accent"
                />
                <span>
                  Activarlo ahora
                  <span className="block text-content-muted">
                    Si no, queda en borrador hasta que alguien que aprueba el plan lo active.
                  </span>
                </span>
              </label>
            )
          : (
              <p className="text-sm text-content-muted">
                El proyecto queda en borrador hasta que alguien que aprueba el plan lo active.
              </p>
            )}

        {error && (
          <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </p>
        )}

        <div className="flex items-center justify-end gap-3">
          <Button type="button" variant="secondary" disabled={isSaving} onClick={close}>
            Cancelar
          </Button>
          <Button type="submit" disabled={!trimmedName || isSaving}>
            {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
            {isSaving ? "Creando…" : "Crear proyecto"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
