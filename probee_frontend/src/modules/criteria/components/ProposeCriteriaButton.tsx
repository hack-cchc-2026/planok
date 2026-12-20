"use client";

import { ListChecks, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { Button, Modal } from "@/shared/ui";
import type { GenerateCriteriaResult } from "@/types";

import { describeGenerateResult } from "../lib";

interface ProposeCriteriaButtonProps {
  /** Lámina desde la que se proponen; sin lámina, todo el proyecto. */
  sheetId?: string | null;
  variant?: "primary" | "secondary";
  /** Desde la pantalla de criterios no hace falta el enlace a ella. */
  showReviewLink?: boolean;
}

export function ProposeCriteriaButton({ sheetId = null, variant = "secondary", showReviewLink = true }: ProposeCriteriaButtonProps) {
  const dataSource = useDataSource();
  const [isRunning, setIsRunning] = useState(false);
  const [result, setResult] = useState<GenerateCriteriaResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const isOpen = result !== null || error !== null;

  async function propose() {
    setIsRunning(true);
    setError(null);
    setResult(null);

    try {
      setResult(await dataSource.generateCriteriaProposals({ sheetId, useModel: true }));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "No se pudieron proponer criterios.");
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
      <Button variant={variant} size="sm" disabled={isRunning} onClick={propose}>
        <Sparkles className="h-4 w-4" aria-hidden />
        {isRunning ? "Proponiendo criterios…" : "Proponer criterios"}
      </Button>

      <Modal
        isOpen={isOpen}
        title="Criterios propuestos"
        onClose={close}
        footer={(
          <div className="flex items-center justify-end gap-3">
            <Button variant="secondary" onClick={close}>Cerrar</Button>
            {showReviewLink && result && result.created > 0 && (
              <Link
                href="/criteria"
                onClick={close}
                className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-brand-600 px-5 text-sm font-semibold text-white hover:bg-brand-700 md:min-h-9"
              >
                <ListChecks className="h-4 w-4" aria-hidden />
                Revisar criterios
              </Link>
            )}
          </div>
        )}
      >
        <div className="flex flex-col gap-3 text-sm text-content">
          {error && <p role="alert" className="font-semibold text-red-700">{error}</p>}
          {result && (
            <>
              <p className="text-base font-semibold text-content-strong">{describeGenerateResult(result)}</p>
              <p className="text-content-muted">
                Se proponen criterios para las partidas que ya existen en cada piso: no se crean partidas ni cambian los pesos.
                Quedan como propuestos hasta que alguien los acepte, edite o descarte.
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
