"use client";

import { Check, Loader2, MessageSquareWarning, Printer, RefreshCw, Send, Trash2 } from "lucide-react";
import { useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { Button } from "@/shared/ui";
import { useToast } from "@/shared/ui/toast";
import type { PaymentStatement } from "@/types";

import { resolveStatementActions } from "../lib";
import { ObservePaymentStatementModal } from "./ObservePaymentStatementModal";

interface PaymentStatementActionsProps {
  statement: PaymentStatement;
  canPrepare: boolean;
  canApprove: boolean;
}

type ActionKey = "recalculate" | "submit" | "approve" | "delete";

export function PaymentStatementActions({ statement, canPrepare, canApprove }: PaymentStatementActionsProps) {
  const dataSource = useDataSource();
  const { showToast } = useToast();
  const [runningAction, setRunningAction] = useState<ActionKey | null>(null);
  const [isObserveOpen, setIsObserveOpen] = useState(false);
  const actions = resolveStatementActions(statement.status, { canPrepare, canApprove });
  const label = `Estado de pago N° ${statement.number}`;

  async function run(key: ActionKey, action: () => Promise<unknown>, successTitle: string) {
    setRunningAction(key);
    try {
      await action();
      showToast({ title: successTitle, tone: "success" });
    }
    catch (caughtError) {
      showToast({
        title: "No se pudo completar la acción",
        message: caughtError instanceof Error ? caughtError.message : undefined,
        tone: "error",
      });
    }
    finally {
      setRunningAction(null);
    }
  }

  function icon(key: ActionKey, Icon: typeof Check) {
    return runningAction === key
      ? <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
      : <Icon className="h-5 w-5" aria-hidden />;
  }

  const isBusy = runningAction !== null;

  return (
    <div className="flex flex-wrap items-center gap-2 print:hidden">
      {actions.canSubmit && (
        <Button
          disabled={isBusy}
          onClick={() => run("submit", () => dataSource.submitPaymentStatement(statement.id), `${label} enviado al mandante`)}
        >
          {icon("submit", Send)}
          Enviar al mandante
        </Button>
      )}
      {actions.canReview && (
        <>
          <Button
            disabled={isBusy}
            onClick={() => run(
              "approve",
              () => dataSource.reviewPaymentStatement(statement.id, { decision: "aprobar" }),
              `${label} aprobado`,
            )}
          >
            {icon("approve", Check)}
            Aprobar
          </Button>
          <Button variant="secondary" disabled={isBusy} onClick={() => setIsObserveOpen(true)}>
            <MessageSquareWarning className="h-5 w-5" aria-hidden />
            Observar
          </Button>
        </>
      )}
      {actions.canRecalculate && (
        <Button
          variant="secondary"
          disabled={isBusy}
          onClick={() => run("recalculate", () => dataSource.recalculatePaymentStatement(statement.id), `${label} recalculado`)}
        >
          {icon("recalculate", RefreshCw)}
          Recalcular
        </Button>
      )}
      <Button variant="secondary" onClick={() => window.print()}>
        <Printer className="h-5 w-5" aria-hidden />
        Imprimir
      </Button>
      {actions.canDelete && (
        <Button
          variant="ghost"
          disabled={isBusy}
          onClick={() => {
            if (window.confirm(`¿Eliminar el ${label.toLowerCase()}? Se podrá preparar de nuevo.`))
              void run("delete", () => dataSource.deletePaymentStatement(statement.id), `${label} eliminado`);
          }}
        >
          {icon("delete", Trash2)}
          Eliminar
        </Button>
      )}

      <ObservePaymentStatementModal
        isOpen={isObserveOpen}
        onClose={() => setIsObserveOpen(false)}
        onSubmit={async (observation) => {
          await dataSource.reviewPaymentStatement(statement.id, { decision: "observar", observation });
          showToast({ title: `${label} observado`, tone: "success" });
        }}
      />
    </div>
  );
}
