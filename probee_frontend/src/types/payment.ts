/** Cómo se paga una partida: entera al verificarse (hito) o por el % verificado (parcial). */
export type PaymentMode = "hito" | "parcial";

export type PaymentStatementStatus = "borrador" | "enviado" | "aprobado" | "observado";

export interface PaymentStatementLine {
  workItemId: string;
  edtCode: string | null;
  chapter: string | null;
  name: string;
  level: number | null;
  weightBp: number;
  contractedAmount: number;
  /** Avance que declara la constructora (Carta Gantt, editable en el borrador); null si no lo trae. */
  declaredPct: number | null;
  verifiedPct: number;
  accumulatedAmount: number;
  previousAmount: number;
  periodAmount: number;
  /** Declarado que aún no se verifica: no se paga en este estado. */
  pendingAmount: number;
  /** Evidencias aprobadas hasta la fecha de corte que respaldan la partida. */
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
}

/** Los totales del período en pesos enteros, con el valor UF del estado de pago. */
export interface PaymentStatementClpTotals {
  periodDirectCost: number;
  overhead: number;
  profit: number;
  net: number;
  retention: number;
  vat: number;
  totalToPay: number;
}

export interface PaymentStatementSummary {
  id: string;
  number: number;
  cutoffDate: string;
  status: PaymentStatementStatus;
  paymentMode: PaymentMode;
  currency: string | null;
  totals: PaymentStatementTotals;
  /** null si el contrato está en UF y no indica su valor. */
  totalsClp: PaymentStatementClpTotals | null;
  preparedAt: string;
  preparedBy: string;
  /** Empresa de cada persona, como era en ese momento. */
  preparedByCompany?: string | null;
  submittedAt: string | null;
  submittedBy: string | null;
  submittedByCompany?: string | null;
  reviewedAt: string | null;
  reviewedBy: string | null;
  reviewedByCompany?: string | null;
  /** Comentario del mandante al observar. */
  reviewComment: string | null;
}

export interface PaymentStatement extends PaymentStatementSummary {
  projectId: string;
  projectName: string;
  ownerName: string | null;
  contractorName: string | null;
  contractMode: string | null;
  ufValue: number | null;
  overheadPct: number;
  profitPct: number;
  retentionPct: number;
  vatPct: number;
  warnings: string[];
  lines: PaymentStatementLine[];
}

/** El mandante aprueba un estado de pago enviado o lo observa con un comentario. */
export type PaymentStatementReview = { decision: "aprobar" } | { decision: "observar"; comment: string };
