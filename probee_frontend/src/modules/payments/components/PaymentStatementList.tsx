import { formatShortDate } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import { Badge } from "@/shared/ui";
import type { PaymentStatementSummary } from "@/types";

import { formatAmount, formatClp, PAYMENT_STATEMENT_STATUS_LABELS, PAYMENT_STATEMENT_STATUS_TONES } from "../lib";

interface PaymentStatementListProps {
  statements: PaymentStatementSummary[];
  selectedNumber: number | null;
  onSelect: (number: number) => void;
}

export function PaymentStatementList({ statements, selectedNumber, onSelect }: PaymentStatementListProps) {
  return (
    <ul aria-label="Estados de pago del proyecto" className="flex gap-3 overflow-x-auto pb-1 print:hidden">
      {statements.map((statement) => (
        <li key={statement.id} className="shrink-0">
          <button
            type="button"
            aria-pressed={statement.number === selectedNumber}
            onClick={() => onSelect(statement.number)}
            className={cn(
              "flex min-w-[200px] flex-col gap-1.5 rounded-2xl border bg-surface px-4 py-3 text-left shadow-card transition-colors",
              statement.number === selectedNumber ? "border-brand-600 ring-2 ring-brand-600/20" : "border-line/[0.08] hover:border-line/25",
            )}
          >
            <span className="flex items-center justify-between gap-2">
              <span className="font-semibold text-content-strong">{`N° ${statement.number}`}</span>
              <Badge tone={PAYMENT_STATEMENT_STATUS_TONES[statement.status]}>
                {PAYMENT_STATEMENT_STATUS_LABELS[statement.status]}
              </Badge>
            </span>
            <span className="text-sm text-content-muted">{`Corte ${formatShortDate(statement.cutoffDate)}`}</span>
            <span className="tabular text-sm font-medium text-content-strong">
              {`${formatAmount(statement.totals.totalToPay, statement.currency)} ${statement.currency ?? ""}`}
            </span>
            {statement.totalsClp && statement.currency !== "CLP" && (
              <span className="tabular text-xs text-content-muted">{formatClp(statement.totalsClp.totalToPay)}</span>
            )}
          </button>
        </li>
      ))}
    </ul>
  );
}
