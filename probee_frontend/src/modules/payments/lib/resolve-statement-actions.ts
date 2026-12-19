import type { PaymentStatementStatus } from "@/types";

export interface StatementActions {
  canRecalculate: boolean;
  canSubmit: boolean;
  canReview: boolean;
}

interface StatementPermissions {
  canPrepare: boolean;
  canApprove: boolean;
}

/** Borrador u observado: la constructora aún puede recalcularlo, cambiar lo declarado y enviarlo. */
export function isEditableStatus(status: PaymentStatementStatus): boolean {
  return status === "borrador" || status === "observado";
}

/** Qué puede hacer la persona con el estado de pago según su estado y sus permisos. */
export function resolveStatementActions(
  status: PaymentStatementStatus,
  { canPrepare, canApprove }: StatementPermissions,
): StatementActions {
  const isEditable = isEditableStatus(status);

  return {
    canRecalculate: canPrepare && isEditable,
    canSubmit: canPrepare && isEditable,
    canReview: canApprove && status === "enviado",
  };
}
