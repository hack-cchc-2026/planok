import { describe, expect, it } from "vitest";

import type { ImportWorkItem } from "@/types";

import { findWorkItemProblems, sumPaymentWeights, updateWorkItem } from "./import-work-items";

function item(id: string, overrides: Partial<ImportWorkItem> = {}): ImportWorkItem {
  return {
    id,
    name: `Partida ${id}`,
    edtCode: id,
    chapter: "OBRA GRUESA",
    level: null,
    plannedStart: "2027-03-01",
    plannedDate: "2027-03-19",
    weightBp: 0,
    kind: "pago",
    declaredPct: null,
    plannedPct: null,
    source: null,
    ...overrides,
  };
}

const ITEMS = [
  item("1.1", { chapter: "OBRAS PROVISORIAS", weightBp: 2500 }),
  item("3.3", { level: -2, weightBp: 2500 }),
  item("3.11", { level: 1, weightBp: 2500 }),
  item("3.12", { level: 2, weightBp: 2500 }),
  item("9.4", { chapter: null, kind: "control" }),
];

describe("import work items", () => {
  it("adds only payment weights", () => {
    expect(sumPaymentWeights(ITEMS)).toBe(10_000);
  });

  it("has no problems when payment weights sum 100 %", () => {
    expect(findWorkItemProblems(ITEMS)).toEqual([]);
  });

  it("reports weights that do not sum 100 % and dates in the wrong order", () => {
    const changed = updateWorkItem(ITEMS, "1.1", { weightBp: 2400, plannedStart: "2027-04-01" });

    expect(findWorkItemProblems(changed)).toEqual([
      "Los pesos de las partidas de pago suman 99,00 %; deben sumar 100 %.",
      "«Partida 1.1» empieza después de su término.",
    ]);
  });

  it("sets the weight to 0 when a work item becomes control", () => {
    const changed = updateWorkItem(ITEMS, "3.12", { kind: "control" });

    expect(changed[3]).toMatchObject({ kind: "control", weightBp: 0 });
    expect(sumPaymentWeights(changed)).toBe(7500);
  });
});
