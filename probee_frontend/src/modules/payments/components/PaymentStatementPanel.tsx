"use client";

import { ErrorState, PageSkeleton } from "@/shared/ui";

import { usePaymentStatement } from "../hooks";
import { PaymentStatementActions } from "./PaymentStatementActions";
import { PaymentStatementDocument } from "./PaymentStatementDocument";

interface PaymentStatementPanelProps {
  statementId: string;
  canPrepare: boolean;
  canApprove: boolean;
}

export function PaymentStatementPanel({ statementId, canPrepare, canApprove }: PaymentStatementPanelProps) {
  const { data: statement, error, isLoading, reload } = usePaymentStatement(statementId);

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!statement || (isLoading && statement.id !== statementId))
    return <PageSkeleton />;

  return (
    <div className="flex flex-col gap-4">
      <PaymentStatementActions statement={statement} canPrepare={canPrepare} canApprove={canApprove} />
      <PaymentStatementDocument statement={statement} />
    </div>
  );
}
