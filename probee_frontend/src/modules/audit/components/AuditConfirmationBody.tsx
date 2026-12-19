import { CheckCircle2, ShieldAlert } from "lucide-react";

import { FLAG_DESCRIPTIONS, FLAG_LABELS } from "@/shared/lib/constants";
import type { Evidence } from "@/types";

interface AuditConfirmationBodyProps {
  evidence: Evidence;
}

export function AuditConfirmationBody({ evidence }: AuditConfirmationBodyProps) {
  return (
    <div role="status" className="flex flex-col gap-5">
      <div className="flex flex-col items-center gap-3 text-center">
        <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700 ring-1 ring-inset ring-emerald-600/20">
          <CheckCircle2 className="h-7 w-7" aria-hidden />
        </span>
        <h3 className="text-xl font-semibold text-content-strong">
          La evidencia quedó pendiente de revisión
        </h3>
      </div>
      {evidence.flags.length > 0 && (
        <div className="flex flex-col gap-3 rounded-xl bg-amber-50 p-4 ring-1 ring-inset ring-amber-600/25">
          <p className="flex items-center gap-2 text-base font-semibold text-amber-900 md:text-sm">
            <ShieldAlert className="h-5 w-5" aria-hidden />
            Se detectaron advertencias
          </p>
          <ul className="flex flex-col gap-2">
            {evidence.flags.map((flag) => (
              <li key={flag} className="text-base text-amber-900 md:text-sm">
                <strong>{FLAG_LABELS[flag]}</strong>
                {`: ${FLAG_DESCRIPTIONS[flag]}`}
              </li>
            ))}
          </ul>
          <p className="text-sm text-amber-900">El revisor las verá junto con la evidencia.</p>
        </div>
      )}
    </div>
  );
}
