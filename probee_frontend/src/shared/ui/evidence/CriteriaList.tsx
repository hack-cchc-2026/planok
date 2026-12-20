import { CheckCircle2, Circle } from "lucide-react";

import { cn } from "@/shared/lib/utils";

interface CriteriaListProps {
  criteria: string[];
  criteriaMet: string[] | null;
  /** Origen de los criterios aceptados desde una especialidad: texto → "ELE-01 · EL-TABL". */
  sources?: Record<string, string>;
}

export function CriteriaList({ criteria, criteriaMet, sources }: CriteriaListProps) {
  return (
    <ul className="flex flex-col gap-2">
      {criteria.map((criterion) => {
        const isMet = criteriaMet?.includes(criterion) ?? false;

        return (
          <li key={criterion} className="flex items-start gap-2.5 text-base md:text-sm">
            {isMet
              ? <CheckCircle2 className="mt-0.5 h-[18px] w-[18px] shrink-0 text-emerald-600" aria-hidden />
              : <Circle className="mt-0.5 h-[18px] w-[18px] shrink-0 text-content-faint" aria-hidden />}

            <span className={cn(isMet ? "text-content-strong" : "text-content-muted")}>
              {criterion}
              {sources?.[criterion] && (
                <span
                  title={`Origen: ${sources[criterion]}`}
                  className="ml-2 inline-flex rounded-full bg-canvas px-2 py-0.5 align-middle text-xs font-semibold text-content-muted ring-1 ring-inset ring-line/15"
                >
                  {sources[criterion].split(" · ")[0]}
                </span>
              )}
            </span>

            <span className="sr-only">{isMet ? "Cumple" : "Sin verificar"}</span>
          </li>
        );
      })}
    </ul>
  );
}
