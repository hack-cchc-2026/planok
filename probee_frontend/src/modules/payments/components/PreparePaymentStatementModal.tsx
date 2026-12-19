"use client";

import { Loader2 } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";

import { Button, Modal } from "@/shared/ui";

interface PreparePaymentStatementModalProps {
  isOpen: boolean;
  defaultCutoffDate: string;
  onClose: () => void;
  onSubmit: (cutoffDate: string | null) => Promise<unknown>;
}

const INPUT_CLASS
  = "h-11 w-full rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 disabled:opacity-60 md:text-sm";

export function PreparePaymentStatementModal({ isOpen, defaultCutoffDate, onClose, onSubmit }: PreparePaymentStatementModalProps) {
  const [cutoffDate, setCutoffDate] = useState(defaultCutoffDate);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      setCutoffDate(defaultCutoffDate);
      setError(null);
    }
  }, [isOpen, defaultCutoffDate]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isSaving)
      return;

    setIsSaving(true);
    setError(null);
    try {
      await onSubmit(cutoffDate || null);
      onClose();
    }
    catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "No se pudo preparar el estado de pago.");
    }
    finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal
      isOpen={isOpen}
      title="Preparar estado de pago"
      description="Se calcula con el presupuesto y las evidencias verificadas hasta la fecha de corte. Se paga lo verificado, no lo declarado."
      onClose={() => !isSaving && onClose()}
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
        <div className="flex flex-col gap-2">
          <label htmlFor="statement-cutoff" className="text-sm font-semibold text-content-strong">Fecha de corte</label>
          <input
            id="statement-cutoff"
            type="date"
            value={cutoffDate}
            disabled={isSaving}
            onChange={(event) => setCutoffDate(event.target.value)}
            className={INPUT_CLASS}
          />
          <p className="text-sm text-content-muted">Debe ser posterior al último estado de pago aprobado.</p>
        </div>

        {error && <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}

        <div className="flex items-center justify-end gap-3">
          <Button type="button" variant="secondary" disabled={isSaving} onClick={onClose}>Cancelar</Button>
          <Button type="submit" disabled={isSaving}>
            {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
            {isSaving ? "Calculando…" : "Preparar"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
