/** Cómo se paga una partida: entera al verificarse (hito) o por el % verificado (parcial). */
export type PaymentMode = "hito" | "parcial";

export type PaymentStatementStatus = "borrador" | "enviado" | "aprobado" | "observado";

export type PaymentStatementDecision = "aprobar" | "observar";

export interface PaymentStatementLine {
  workItemId: string;
  edtCode: string | null;
  chapter: string | null;
  name: string;
  level: number | null;
  weightBp: number;
  contractedAmount: number;
  /** Avance que declara la constructora en su programa; null si no lo trae. */
  declaredPct: number | null;
  verifiedPct: number;
  accumulatedAmount: number;
  previousAmount: number;
  periodAmount: number;
  /** Declarado que aún no se verifica: no se paga en este estado. */
  pendingAmount: number;
  evidenceIds: string[];
}

export interface PaymentStatementTotals {
  contractedDirectCost: number;
  declaredDirectCost: number;
  verifiedDirectCost: number;
  pendingDirectCost: number;
  previousDirectCost: number;
  periodDirectCost: number;
  overhead: number;
  profit: number;
  net: number;
  retention: number;
  vat: number;
  totalToPay: number;
  verifiedPct: number;
  declaredPct: number;
  totalToPayClp: number | null;
}

export interface PaymentStatementSummary {
  id: string;
  number: number;
  cutoffDate: string;
  status: PaymentStatementStatus;
  paymentMode: PaymentMode;
  currency: string | null;
  totals: PaymentStatementTotals;
  createdAt: string;
  createdBy: string;
  submittedAt: string | null;
  submittedBy: string | null;
  reviewedAt: string | null;
  reviewedBy: string | null;
  observation: string | null;
}

export interface PaymentStatement extends PaymentStatementSummary {
  projectId: string;
  projectName: string;
  ownerName: string | null;
  contractorName: string | null;
  ufValue: number | null;
  overheadPct: number;
  profitPct: number;
  retentionPct: number;
  vatPct: number;
  warnings: string[];
  lines: PaymentStatementLine[];
}

export interface PaymentStatementReview {
  decision: PaymentStatementDecision;
  observation?: string;
}
