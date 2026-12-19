import { AlertTriangle, CheckCircle2, XCircle } from "lucide-react";

import { Card } from "@/shared/ui";
import type { ImportWarning } from "@/types";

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
    <Card className="flex flex-col gap-4 p-5">
      <div className="flex flex-col gap-1">
        <h2 className="text-lg font-semibold text-content-strong">4. Revisa las advertencias</h2>
        <p className="text-sm text-content-muted">
          Las advertencias no impiden guardar. Lo marcado en rojo sí: corrígelo en el paso de partidas.
        </p>
      </div>

      {problems.length > 0 && (
        <ul className="flex flex-col gap-2" aria-label="Problemas que impiden guardar">
          {problems.map((problem) => (
            <li key={problem} className="flex gap-2 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">
              <XCircle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
              {problem}
            </li>
          ))}
        </ul>
      )}

      {warnings.length > 0
        ? (
            <ul className="flex flex-col gap-2" aria-label="Advertencias">
              {warnings.map((warning) => (
                <li key={`${warning.origin}-${warning.message}`} className="flex gap-2 rounded-xl bg-amber-50 px-3 py-2 text-sm text-amber-800">
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
                  <span>
                    <span className="font-semibold">{`${ORIGIN_LABELS[warning.origin] ?? warning.origin}: `}</span>
                    {warning.message}
                  </span>
                </li>
              ))}
            </ul>
          )
        : (
            <p className="flex items-center gap-2 text-sm text-emerald-700">
              <CheckCircle2 className="h-4 w-4" aria-hidden />
              Los documentos no dejaron advertencias.
            </p>
          )}
    </Card>
  );
}
