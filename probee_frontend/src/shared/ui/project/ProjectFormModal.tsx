"use client";

import { Loader2 } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";

import type { ProjectFormValues } from "@/shared/lib/project-selection";
import type { PaymentMode, ProjectSummary } from "@/types";

import { Button } from "../Button";
import { Modal } from "../Modal";

export const PROJECT_NAME_MAX_LENGTH = 200;
export const PROJECT_ADDRESS_MAX_LENGTH = 300;
const DATES_ORDER_MESSAGE = "La fecha de término no puede ser anterior a la de inicio.";

interface ProjectFormModalProps {
  isOpen: boolean;
  /** Sin proyecto se crea uno nuevo; con proyecto se editan sus datos. */
  project?: ProjectSummary | null;
  onClose: () => void;
  onSubmit: (values: ProjectFormValues) => Promise<unknown>;
  /** Quien tiene «Presupuesto y pagos: preparar» elige cómo se pagan las partidas. */
  canChoosePaymentMode?: boolean;
}

function valuesFor(project: ProjectSummary | null | undefined): ProjectFormValues {
  return {
    name: project?.name ?? "",
    address: project?.address ?? "",
    startDate: project?.startDate ?? "",
    endDate: project?.endDate ?? "",
    cutoffDate: project?.cutoffDate ?? "",
    ...(project ? { paymentMode: project.paymentMode ?? "hito" } : {}),
  };
}

const INPUT_CLASS
  = "h-11 w-full rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 disabled:opacity-60 md:text-sm";
const LABEL_CLASS = "text-sm font-semibold text-content-strong";

export function ProjectFormModal({ isOpen, project, onClose, onSubmit, canChoosePaymentMode = false }: ProjectFormModalProps) {
  const isEditing = Boolean(project);
  const [values, setValues] = useState<ProjectFormValues>(() => valuesFor(project));
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      setValues(valuesFor(project));
      setError(null);
    }
  }, [isOpen, project]);

  const hasName = values.name.trim() !== "";
  const hasInvalidDates = values.startDate !== "" && values.endDate !== "" && values.endDate < values.startDate;

  function update(field: keyof ProjectFormValues, value: string) {
    setValues((current) => ({ ...current, [field]: value }));
  }

  function close() {
    if (!isSaving)
      onClose();
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!hasName || hasInvalidDates || isSaving)
      return;

    setIsSaving(true);
    setError(null);

    try {
      await onSubmit(values);
      onClose();
    }
    catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "No se pudo guardar el proyecto.");
    }
    finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal
      isOpen={isOpen}
      title={isEditing ? "Editar proyecto" : "Nuevo proyecto"}
      description={isEditing
        ? "Cambia el nombre y los datos del proyecto."
        : "Cada proyecto tiene sus propios recintos, partidas, evidencias, panel e informe. Nace en borrador."}
      onClose={close}
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
        <div className="flex flex-col gap-2">
          <label htmlFor="project-name" className={LABEL_CLASS}>Nombre del proyecto</label>
          <input
            id="project-name"
            value={values.name}
            maxLength={PROJECT_NAME_MAX_LENGTH}
            required
            autoFocus
            disabled={isSaving}
            placeholder="Por ejemplo, Teatro Norte"
            onChange={(event) => update("name", event.target.value)}
            className={INPUT_CLASS}
          />
        </div>

        <div className="flex flex-col gap-2">
          <label htmlFor="project-address" className={LABEL_CLASS}>
            Dirección
            {" "}
            <span className="font-normal text-content-muted">(opcional)</span>
          </label>
          <input
            id="project-address"
            value={values.address}
            maxLength={PROJECT_ADDRESS_MAX_LENGTH}
            disabled={isSaving}
            placeholder="Calle, número y comuna"
            onChange={(event) => update("address", event.target.value)}
            aria-describedby="project-address-hint"
            className={INPUT_CLASS}
          />
          <p id="project-address-hint" className="text-sm text-content-muted">
            Con la dirección se ubica la obra en el mapa: las fotos de evidencia se comparan con un radio de 150 m.
            Es necesaria para activar el proyecto.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div className="flex flex-col gap-2">
            <label htmlFor="project-start" className={LABEL_CLASS}>
              Fecha de inicio
              {" "}
              <span className="font-normal text-content-muted">(opcional)</span>
            </label>
            <input
              id="project-start"
              type="date"
              value={values.startDate}
              disabled={isSaving}
              onChange={(event) => update("startDate", event.target.value)}
              className={INPUT_CLASS}
            />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="project-end" className={LABEL_CLASS}>
              Fecha de término
              {" "}
              <span className="font-normal text-content-muted">(opcional)</span>
            </label>
            <input
              id="project-end"
              type="date"
              value={values.endDate}
              min={values.startDate || undefined}
              disabled={isSaving}
              aria-describedby={hasInvalidDates ? "project-dates-hint" : undefined}
              onChange={(event) => update("endDate", event.target.value)}
              className={INPUT_CLASS}
            />
          </div>
        </div>

        {hasInvalidDates && (
          <p id="project-dates-hint" className="text-sm text-red-700">{DATES_ORDER_MESSAGE}</p>
        )}

        {isEditing && (
          <div className="flex flex-col gap-2">
            <label htmlFor="project-cutoff" className={LABEL_CLASS}>
              Fecha de corte
              {" "}
              <span className="font-normal text-content-muted">(opcional; sin ella se usa la fecha de hoy)</span>
            </label>
            <input
              id="project-cutoff"
              type="date"
              value={values.cutoffDate}
              disabled={isSaving}
              onChange={(event) => update("cutoffDate", event.target.value)}
              className={INPUT_CLASS}
            />
          </div>
        )}

        {isEditing && canChoosePaymentMode && (
          <div className="flex flex-col gap-2">
            <label htmlFor="project-payment-mode" className={LABEL_CLASS}>Modo de pago</label>
            <select
              id="project-payment-mode"
              value={values.paymentMode}
              disabled={isSaving}
              onChange={(event) => update("paymentMode", event.target.value as PaymentMode)}
              className={INPUT_CLASS}
            >
              <option value="hito">Por hito: la partida se paga entera cuando se verifica</option>
              <option value="parcial">Por avance parcial: se paga el % que verifica el auditor</option>
            </select>
            <p className="text-sm text-content-muted">Se fija al preparar el primer estado de pago.</p>
          </div>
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
          <Button type="submit" disabled={!hasName || hasInvalidDates || isSaving}>
            {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
            {isSaving ? "Guardando…" : isEditing ? "Guardar cambios" : "Crear proyecto"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
