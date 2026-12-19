import { AlertTriangle, MessageSquareWarning } from "lucide-react";

import type { PaymentStatement } from "@/types";

import { PaymentStatementHeader } from "./PaymentStatementHeader";
import { PaymentStatementLines } from "./PaymentStatementLines";
import { PaymentStatementSignatures } from "./PaymentStatementSignatures";
import { PaymentStatementTotals } from "./PaymentStatementTotals";

interface PaymentStatementDocumentProps {
  statement: PaymentStatement;
  /** Borrador u observado y la persona prepara estados de pago. */
  canEditDeclared?: boolean;
}

/** El estado de pago como se imprime: encabezado y totales en la primera hoja A4, detalle después. */
export function PaymentStatementDocument({ statement, canEditDeclared = false }: PaymentStatementDocumentProps) {
  return (
    <article aria-label={`Estado de pago N° ${statement.number}`} className="flex flex-col gap-4 print:gap-2.5">
      <PaymentStatementHeader statement={statement} />

      {statement.reviewComment && (
        <div className="flex gap-2 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-800 print:text-[11px]">
          <MessageSquareWarning className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
          <p>
            <span className="font-semibold">Observación del mandante: </span>
            {statement.reviewComment}
          </p>
        </div>
      )}

      <PaymentStatementTotals statement={statement} />

      {statement.warnings.length > 0 && (
        <ul className="flex flex-col gap-1 rounded-xl bg-amber-50 px-3 py-2 text-sm text-amber-900 print:text-[11px]">
          {statement.warnings.map((warning) => (
            <li key={warning} className="flex gap-2">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
              {warning}
            </li>
          ))}
        </ul>
      )}

      <PaymentStatementSignatures statement={statement} />
      <PaymentStatementLines statement={statement} canEditDeclared={canEditDeclared} />
    </article>
  );
}
