import { formatDateTime, formatPerson } from "@/shared/lib/format";
import type { PaymentStatement } from "@/types";

interface PaymentStatementSignaturesProps {
  statement: PaymentStatement;
}

export function PaymentStatementSignatures({ statement }: PaymentStatementSignaturesProps) {
  const reviewLabel = statement.status === "observado" ? "Observado por" : "Aprobado por (mandante)";
  const entries = [
    ["Preparado por", statement.preparedBy && formatPerson(statement.preparedBy, statement.preparedByCompany), statement.preparedAt],
    ["Enviado por", statement.submittedBy && formatPerson(statement.submittedBy, statement.submittedByCompany), statement.submittedAt],
    [reviewLabel, statement.reviewedBy && formatPerson(statement.reviewedBy, statement.reviewedByCompany), statement.reviewedAt],
  ] as const;

  return (
    <section aria-label="Firmas" className="grid gap-4 border-t border-line/15 pt-4 text-sm print:break-inside-avoid print:grid-cols-3 print:text-[11px] sm:grid-cols-3">
      {entries.map(([label, name, at]) => (
        <div key={label} className="flex flex-col gap-1">
          <p className="text-content-muted">{label}</p>
          <p className="min-h-6 border-b border-line/25 pb-1 font-medium text-content-strong">{name ?? ""}</p>
          <p className="text-content-muted">{at && name ? formatDateTime(at) : "Pendiente"}</p>
        </div>
      ))}
    </section>
  );
}
