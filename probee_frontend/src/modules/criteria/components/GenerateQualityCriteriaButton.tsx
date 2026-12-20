"use client";

import { Sparkles } from "lucide-react";
import { useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { Button, Modal } from "@/shared/ui";
import type { QualityCriteriaResult } from "@/types";

export function describeQualityCriteriaResult(result: QualityCriteriaResult): string {
  if (result.workItemsWithNewCriteria === 0)
    return "No se agregaron criterios: todas las partidas de pago ya tienen criterios, o el asistente no pudo redactarlos.";

  const count = result.workItemsWithNewCriteria;
  return `El asistente redactó criterios de calidad para ${count} ${count === 1 ? "partida" : "partidas"}.`;
}

export function GenerateQualityCriteriaButton() {
  const dataSource = useDataSource();
  const [isRunning, setIsRunning] = useState(false);
  const [result, setResult] = useState<QualityCriteriaResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const isOpen = result !== null || error !== null;

  async function generate() {
    setIsRunning(true);
    setError(null);
    setResult(null);

    try {
      setResult(await dataSource.generateQualityCriteria());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "No se pudieron redactar los criterios de calidad.");
    } finally {
      setIsRunning(false);
    }
  }

  function close() {
    setResult(null);
    setError(null);
  }

  return (
    <>
      <Button variant="secondary" size="sm" disabled={isRunning} onClick={generate}>
        <Sparkles className="h-4 w-4" aria-hidden />
        {isRunning ? "Redactando criterios…" : "Criterios de calidad con IA"}
      </Button>

      <Modal
        isOpen={isOpen}
        title="Criterios de calidad con IA"
        onClose={close}
        footer={<div className="flex justify-end"><Button variant="secondary" onClick={close}>Cerrar</Button></div>}
      >
        <div className="flex flex-col gap-3 text-sm text-content">
          {error && <p role="alert" className="font-semibold text-red-700">{error}</p>}
          {result && (
            <>
              <p className="text-base font-semibold text-content-strong">{describeQualityCriteriaResult(result)}</p>
              <p className="text-content-muted">
                Solo se redactan para partidas de pago sin criterios y no necesitan planos. Quedan aceptados y marcados
                «Sugerido por IA»: puedes corregirlos desde el detalle de cada partida.
              </p>
              {result.warnings.length > 0 && (
                <ul className="flex list-disc flex-col gap-1 pl-5 text-amber-800">
                  {result.warnings.map((warning) => <li key={warning}>{warning}</li>)}
                </ul>
              )}
            </>
          )}
        </div>
      </Modal>
    </>
  );
}
