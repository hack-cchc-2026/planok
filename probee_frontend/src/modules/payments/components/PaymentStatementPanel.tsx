"use client";

import { ErrorState, PageSkeleton } from "@/shared/ui";

import { usePaymentStatement } from "../hooks";
import { isEditableStatus } from "../lib";
import { PaymentStatementActions } from "./PaymentStatementActions";
import { PaymentStatementDocument } from "./PaymentStatementDocument";

interface PaymentStatementPanelProps {
  number: number;
  canPrepare: boolean;
  canApprove: boolean;
}

export function PaymentStatementPanel({ number, canPrepare, canApprove }: PaymentStatementPanelProps) {
  const { data: statement, error, isLoading, reload } = usePaymentStatement(number);

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!statement || (isLoading && statement.number !== number))
    return <PageSkeleton />;

  return (
    <div className="flex flex-col gap-4">
      <PaymentStatementActions statement={statement} canPrepare={canPrepare} canApprove={canApprove} />
      <PaymentStatementDocument statement={statement} canEditDeclared={canPrepare && isEditableStatus(statement.status)} />
    </div>
  );
}
