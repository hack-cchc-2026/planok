import { formatLongDate, formatPerson, formatShortDate } from "@/shared/lib/format";
import { Badge, BrandMark } from "@/shared/ui";
import type { PaymentStatement } from "@/types";

import {
  currencyLabel,
  formatClp,
  PAYMENT_MODE_SHORT_LABELS,
  PAYMENT_STATEMENT_STATUS_LABELS,
  PAYMENT_STATEMENT_STATUS_TONES,
} from "../lib";

interface PaymentStatementHeaderProps {
  statement: PaymentStatement;
}

export function PaymentStatementHeader({ statement }: PaymentStatementHeaderProps) {
  const fields = [
    ["Fecha de corte", formatLongDate(statement.cutoffDate)],
    ["Mandante", statement.ownerName ?? "Sin informar"],
    ["Constructora", statement.contractorName ?? "Sin informar"],
    ["Contrato", statement.contractMode ?? "Sin informar"],
    ["Modo de pago", PAYMENT_MODE_SHORT_LABELS[statement.paymentMode]],
    [
      "Moneda",
      statement.currency === "UF" && statement.ufValue
        ? `UF (valor ${formatClp(statement.ufValue)})`
        : currencyLabel(statement.currency),
    ],
  ] as const;

  return (
    <header className="flex flex-col gap-3 border-b border-line/15 pb-4 print:gap-1 print:pb-2">
      <div className="flex items-center gap-2">
        <BrandMark showName={false} />
        <p className="text-base font-semibold text-content-muted print:text-xs md:text-sm">Probee · Estado de pago</p>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="text-2xl font-semibold tracking-tight text-content-strong print:text-xl">
          {`Estado de pago N° ${statement.number}`}
        </h1>
        <Badge tone={PAYMENT_STATEMENT_STATUS_TONES[statement.status]}>
          {PAYMENT_STATEMENT_STATUS_LABELS[statement.status]}
        </Badge>
      </div>
      <p className="text-lg font-medium text-content-strong print:text-sm">{statement.projectName}</p>
      <dl className="grid gap-x-6 gap-y-1 text-base text-content print:grid-cols-3 print:text-xs sm:grid-cols-2 md:text-sm lg:grid-cols-3">
        {fields.map(([label, value]) => (
          <div key={label} className="flex gap-1.5">
            <dt className="text-content-muted">{`${label}:`}</dt>
            <dd className="font-medium text-content-strong">{value}</dd>
          </div>
        ))}
        <div className="flex gap-1.5">
          <dt className="text-content-muted">Preparó:</dt>
          <dd className="font-medium text-content-strong">{`${formatPerson(statement.preparedBy, statement.preparedByCompany)}, ${formatShortDate(statement.preparedAt.slice(0, 10))}`}</dd>
        </div>
      </dl>
    </header>
  );
}
