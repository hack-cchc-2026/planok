import { describe, expect, it } from "vitest";

import type { PaymentStatementLine } from "@/types";

import { formatAmount, groupLinesByChapter, resolveStatementActions } from ".";

function line(overrides: Partial<PaymentStatementLine>): PaymentStatementLine {
  return {
    workItemId: "P1",
    edtCode: "1.1",
    chapter: "OBRAS PRELIMINARES",
    name: "Instalación de faena",
    level: null,
    weightBp: 1000,
    contractedAmount: 200,
    declaredPct: 100,
    verifiedPct: 100,
    accumulatedAmount: 200,
    previousAmount: 0,
    periodAmount: 200,
    pendingAmount: 0,
    evidenceIds: ["E1"],
    ...overrides,
  };
}

describe("formatAmount", () => {
  it("shows UF with two Chilean decimals and pesos without decimals", () => {
    expect(formatAmount(1442.5, "UF")).toBe("1.442,50");
    expect(formatAmount(1234567.4, "CLP")).toBe("$ 1.234.567");
  });
});

describe("groupLinesByChapter", () => {
  it("keeps the order and adds up each chapter", () => {
    const groups = groupLinesByChapter([
      line({}),
      line({ workItemId: "P2", contractedAmount: 100, accumulatedAmount: 0, periodAmount: 0, pendingAmount: 100 }),
      line({ workItemId: "P3", chapter: "OBRA GRUESA" }),
      line({ workItemId: "P4", chapter: null }),
    ]);

    expect(groups.map((group) => group.chapter)).toEqual(["OBRAS PRELIMINARES", "OBRA GRUESA", "Sin capítulo"]);
    expect(groups[0]).toMatchObject({ contractedAmount: 300, periodAmount: 200, pendingAmount: 100 });
  });
});

describe("resolveStatementActions", () => {
  it("lets the preparer change a draft and the owner review only a submitted statement", () => {
    expect(resolveStatementActions("borrador", { canPrepare: true, canApprove: false })).toEqual({
      canRecalculate: true,
      canSubmit: true,
      canReview: false,
      canDelete: true,
    });
    expect(resolveStatementActions("enviado", { canPrepare: true, canApprove: true })).toEqual({
      canRecalculate: false,
      canSubmit: false,
      canReview: true,
      canDelete: false,
    });
    expect(resolveStatementActions("aprobado", { canPrepare: true, canApprove: true }).canReview).toBe(false);
  });
});
