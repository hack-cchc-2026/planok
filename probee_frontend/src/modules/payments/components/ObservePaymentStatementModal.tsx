"use client";

import { Loader2 } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";

import { Button, Modal } from "@/shared/ui";

const MAX_OBSERVATION_LENGTH = 1000;

interface ObservePaymentStatementModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (observation: string) => Promise<unknown>;
}

export function ObservePaymentStatementModal({ isOpen, onClose, onSubmit }: ObservePaymentStatementModalProps) {
  const [observation, setObservation] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const hasText = observation.trim() !== "";

  useEffect(() => {
    if (isOpen) {
      setObservation("");
      setError(null);
    }
  }, [isOpen]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!hasText || isSaving)
      return;

    setIsSaving(true);
    setError(null);
    try {
      await onSubmit(observation.trim());
      onClose();
    }
    catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "No se pudo observar el estado de pago.");
    }
    finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal
      isOpen={isOpen}
      title="Observar estado de pago"
      description="La constructora verá tu observación y podrá recalcularlo y volver a enviarlo."
      onClose={() => !isSaving && onClose()}
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
        <div className="flex flex-col gap-2">
          <label htmlFor="statement-observation" className="text-sm font-semibold text-content-strong">Observación</label>
          <textarea
            id="statement-observation"
            value={observation}
            rows={4}
            maxLength={MAX_OBSERVATION_LENGTH}
            autoFocus
            disabled={isSaving}
            placeholder="Por ejemplo, falta respaldo de la partida 2.2"
            onChange={(event) => setObservation(event.target.value)}
            className="w-full rounded-xl border border-line/15 bg-surface px-3 py-2 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm"
          />
        </div>

        {error && <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}

        <div className="flex items-center justify-end gap-3">
          <Button type="button" variant="secondary" disabled={isSaving} onClick={onClose}>Cancelar</Button>
          <Button type="submit" disabled={!hasText || isSaving}>
            {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
            Observar
          </Button>
        </div>
      </form>
    </Modal>
  );
}
