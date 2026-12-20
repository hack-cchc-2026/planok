import { AlertTriangle, CheckCircle2, XCircle } from "lucide-react";

import type { ImportWarning } from "@/types";

import { StepCard } from "./StepCard";

const ORIGIN_LABELS: Record<string, string> = {
  presupuesto: "Presupuesto",
  gantt: "Gantt",
  ficha: "Ficha",
  propuesta: "Propuesta",
};

interface WarningsStepProps {
  warnings: ImportWarning[];
  problems: string[];
}

export function WarningsStep({ warnings, problems }: WarningsStepProps) {
  return (
    <StepCard
      title="4. Revisa las advertencias"
      description="Las advertencias no impiden guardar. Lo marcado en rojo sí: corrígelo en el paso de partidas."
      aside={(
        <div className="flex shrink-0 flex-wrap gap-2 text-sm">
          <span className="tabular rounded-full bg-red-50 px-3 py-1.5 font-medium text-red-700 ring-1 ring-inset ring-red-600/20">
            {problems.length === 1 ? "1 bloqueo" : `${problems.length} bloqueos`}
          </span>
          <span className="tabular rounded-full bg-amber-50 px-3 py-1.5 font-medium text-amber-800 ring-1 ring-inset ring-amber-600/20">
            {warnings.length === 1 ? "1 advertencia" : `${warnings.length} advertencias`}
          </span>
        </div>
      )}
    >
      {problems.length > 0 && (
        <ul className="flex flex-col overflow-hidden rounded-xl border border-red-200/70" aria-label="Problemas que impiden guardar">
          {problems.map((problem) => (
            <li key={problem} className="flex gap-3 border-b border-red-200/60 bg-red-50/60 px-4 py-3 text-base text-red-800 last:border-b-0 md:text-sm">
              <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-600" aria-hidden />
              {problem}
            </li>
          ))}
        </ul>
      )}
      {warnings.length > 0
        ? (
            <ul className="flex flex-col overflow-hidden rounded-xl border border-line/[0.08]" aria-label="Advertencias">
              {warnings.map((warning) => (
                <li
                  key={`${warning.origin}-${warning.message}`}
                  className="flex gap-3 border-b border-line/[0.06] px-4 py-3 text-base text-content last:border-b-0 md:text-sm"
                >
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" aria-hidden />
                  <span className="flex min-w-0 flex-col gap-0.5 sm:flex-row sm:gap-2">
                    <span className="shrink-0 font-semibold text-content-strong">{`${ORIGIN_LABELS[warning.origin] ?? warning.origin}: `}</span>
                    <span>{warning.message}</span>
                  </span>
                </li>
              ))}
            </ul>
          )
        : (
            <p className="flex items-center gap-2 rounded-xl bg-emerald-50 px-4 py-3 text-base text-emerald-800 ring-1 ring-inset ring-emerald-600/15 md:text-sm">
              <CheckCircle2 className="h-4 w-4" aria-hidden />
              Los documentos no dejaron advertencias.
            </p>
          )}
    </StepCard>
  );
}
