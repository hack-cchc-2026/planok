import { Sparkles } from "lucide-react";

import type { ArrangePlanResult } from "@/types";

interface ArrangementSummaryProps {
  result: ArrangePlanResult | null;
  error: string | null;
}

function plural(count: number, one: string, many: string): string {
  return `${count} ${count === 1 ? one : many}`;
}

export function ArrangementSummary({ result, error }: ArrangementSummaryProps) {
  if (error) {
    return (
      <p role="alert" className="rounded-xl bg-amber-50 px-3 py-2 text-sm text-amber-900">
        {`Las partidas se guardaron, pero ${error.charAt(0).toLowerCase()}${error.slice(1)} Puedes hacerlo a mano en la vista del plano.`}
      </p>
    );
  }

  if (!result)
    return null;

  return (
    <div className="flex flex-col gap-2 rounded-xl bg-canvas p-3 text-sm text-content">
      {result.sheetId && (
        <p>
          {`${plural(result.assigned, "partida quedó", "partidas quedaron")} en su recinto del plano`}
          {result.unassigned > 0 && ` y ${plural(result.unassigned, "quedó", "quedaron")} sin recinto (las de toda la obra o las que no se pudieron ubicar). Puedes cambiarlo desde el detalle de cada partida.`}
        </p>
      )}
      {result.layers > 0 && (
        <p>{`${plural(result.layers, "especialidad quedó", "especialidades quedaron")} como capa de la lámina: ya puedes usar «Proponer criterios».`}</p>
      )}
      {result.assignedByModel > 0 && (
        <p className="flex items-start gap-2">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0 text-brand-600" aria-hidden />
          {`El asistente ubicó ${plural(result.assignedByModel, "partida dudosa", "partidas dudosas")}.`}
        </p>
      )}
      {result.workItemsWithNewCriteria > 0 && (
        <p className="flex items-start gap-2">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0 text-brand-600" aria-hidden />
          {`El asistente redactó criterios de calidad para ${plural(result.workItemsWithNewCriteria, "partida", "partidas")}: van marcados «Sugerido por IA» y se corrigen desde el detalle de la partida.`}
        </p>
      )}
      {result.warnings.map((warning) => (
        <p key={warning} className="text-content-muted">{warning}</p>
      ))}
    </div>
  );
}
