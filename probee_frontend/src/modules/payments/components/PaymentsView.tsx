"use client";

import { Plus, Receipt } from "lucide-react";
import { useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { hasPermission } from "@/shared/lib/permissions";
import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { useSession } from "@/shared/lib/session";
import { Button, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";

import { usePaymentStatements } from "../hooks";
import { PaymentStatementList } from "./PaymentStatementList";
import { PaymentStatementPanel } from "./PaymentStatementPanel";
import { PreparePaymentStatementModal } from "./PreparePaymentStatementModal";

export function PaymentsView() {
  const { user } = useSession();

  if (user && !hasPermission(user.permissions, "budget", "read")) {
    return (
      <EmptyState
        icon={Receipt}
        title="Sin permiso para los estados de pago"
        message="Los estados de pago requieren el permiso «Presupuesto y pagos: ver»."
      />
    );
  }

  return <PaymentsContent />;
}

function PaymentsContent() {
  const { user } = useSession();
  const dataSource = useDataSource();
  const selection = useProjectSelectionContext();
  const { data: statements, error, reload } = usePaymentStatements();
  const [selectedNumber, setSelectedNumber] = useState<number | null>(null);
  const [isPrepareOpen, setIsPrepareOpen] = useState(false);
  const canPrepare = hasPermission(user?.permissions, "budget", "write");
  const canApprove = hasPermission(user?.permissions, "budget", "approve");
  const project = selection?.selectedProject ?? null;
  const isActive = project?.status === "activo";

  if (error && !statements)
    return <ErrorState message={error} onRetry={reload} />;

  if (!statements)
    return <PageSkeleton />;

  const activeNumber = statements.some((statement) => statement.number === selectedNumber)
    ? selectedNumber
    : statements[0]?.number ?? null;

  // Solo uno abierto a la vez: el siguiente se prepara cuando el mandante aprueba el actual.
  const hasOpenStatement = statements.some((statement) => statement.status !== "aprobado");
  const prepareButton = canPrepare && isActive && !hasOpenStatement
    ? (
        <Button onClick={() => setIsPrepareOpen(true)} className="print:hidden">
          <Plus className="h-5 w-5" aria-hidden />
          Preparar estado de pago
        </Button>
      )
    : null;

  return (
    <div className="mx-auto flex w-full max-w-[1100px] flex-col gap-6 p-4 print:max-w-none print:gap-0 print:p-0 md:p-8">
      <div className="print:hidden">
        <PageHeader
          title="Estados de pago"
          description="Se paga lo verificado en terreno, no lo declarado. La constructora prepara y envía; el mandante aprueba u observa."
          action={prepareButton}
        />
      </div>

      {statements.length === 0
        ? (
            <EmptyState
              icon={Receipt}
              title="Aún no hay estados de pago"
              message={canPrepare
                ? isActive
                  ? "Prepara el primero: se calcula con el presupuesto importado y las evidencias aprobadas."
                  : "El proyecto debe estar activo para preparar estados de pago."
                : "Cuando la constructora prepare uno, aparecerá aquí."}
            />
          )
        : (
            <>
              <PaymentStatementList statements={statements} selectedNumber={activeNumber} onSelect={setSelectedNumber} />
              {activeNumber !== null && (
                <PaymentStatementPanel number={activeNumber} canPrepare={canPrepare} canApprove={canApprove} />
              )}
            </>
          )}

      <PreparePaymentStatementModal
        isOpen={isPrepareOpen}
        defaultCutoffDate={project?.today ?? ""}
        onClose={() => setIsPrepareOpen(false)}
        onSubmit={async (cutoffDate) => {
          const created = await dataSource.createPaymentStatement(cutoffDate);
          setSelectedNumber(created.number);
        }}
      />
    </div>
  );
}
