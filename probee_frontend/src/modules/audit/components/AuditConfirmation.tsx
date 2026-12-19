"use client";

import { CheckCircle2, ShieldAlert } from "lucide-react";
import Link from "next/link";

import { FLAG_DESCRIPTIONS, FLAG_LABELS } from "@/shared/lib/constants";
import { Button, Card } from "@/shared/ui";
import type { Evidence } from "@/types";

interface AuditConfirmationProps {
  evidence: Evidence;
  workItemName: string;
  onRegisterAnother: () => void;
}

export function AuditConfirmation({
  evidence,
  workItemName,
  onRegisterAnother,
}: AuditConfirmationProps) {
  return (
    <Card className="mx-auto flex w-full max-w-xl flex-col gap-5 p-6" role="status">
      <div className="flex flex-col items-center gap-3 text-center">
        <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700 ring-1 ring-inset ring-emerald-600/20">
          <CheckCircle2 className="h-7 w-7" aria-hidden />
        </span>
        <h2 className="text-xl font-semibold text-content-strong">
          La evidencia quedó pendiente de revisión
        </h2>
        <p className="text-base text-content-muted md:text-sm">{workItemName}</p>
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
          <p className="text-sm text-amber-900">
            El revisor las verá junto con la evidencia.
          </p>
        </div>
      )}
      <div className="flex flex-col gap-3 sm:flex-row">
        <Button className="flex-1" onClick={onRegisterAnother}>
          Registrar otra
        </Button>
        <Link
          href={`/plan?workItem=${evidence.workItemId}`}
          className="inline-flex min-h-12 flex-1 items-center justify-center rounded-xl border border-line/15 bg-surface px-5 text-base font-semibold text-content-strong shadow-button hover:bg-hover/[0.04] md:min-h-11 md:text-sm"
        >
          Ver en el plano
        </Link>
      </div>
    </Card>
  );
}
