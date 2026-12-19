import type { PaymentStatementStatus } from "@/types";

export interface StatementActions {
  canRecalculate: boolean;
  canSubmit: boolean;
  canReview: boolean;
  canDelete: boolean;
}

interface StatementPermissions {
  canPrepare: boolean;
  canApprove: boolean;
}

/** Qué puede hacer la persona con el estado de pago según su estado y sus permisos. */
export function resolveStatementActions(
  status: PaymentStatementStatus,
  { canPrepare, canApprove }: StatementPermissions,
): StatementActions {
  const isEditable = status === "borrador" || status === "observado";

  return {
    canRecalculate: canPrepare && isEditable,
    canSubmit: canPrepare && isEditable,
    canReview: canApprove && status === "enviado",
    canDelete: canPrepare && isEditable,
  };
}
