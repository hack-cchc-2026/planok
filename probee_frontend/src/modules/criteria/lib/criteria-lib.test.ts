import { describe, expect, it } from "vitest";

import type { CriteriaProposal, GenerateCriteriaResult } from "@/types";

import { describeGenerateResult, filterProposals, groupProposals, sourceCode } from ".";

function proposal(id: string, level: number | null, workItemId: string, status: CriteriaProposal["status"] = "propuesto"): CriteriaProposal {
  return {
    id,
    workItemId,
    workItemName: workItemId,
    edtCode: null,
    level,
    sheetId: null,
    text: id,
    discipline: "electrica",
    sourceKind: "capa",
    sourceRef: "ELE-01 · EL-TABL",
    method: "reglas",
    status,
    createdAt: "",
    createdBy: "Ana",
    reviewedAt: null,
    reviewedBy: null,
  };
}

function result(overrides: Partial<GenerateCriteriaResult>): GenerateCriteriaResult {
  return { created: 0, byRules: 0, byModel: 0, repeated: 0, usedModel: false, warnings: [], proposals: [], ...overrides };
}

describe("criteria lib", () => {
  it("groups by floor, with the whole project last, and by activity in the server order", () => {
    const groups = groupProposals([proposal("a", 5, "IE5"), proposal("b", null, "G"), proposal("c", 2, "OG2"), proposal("d", 5, "IE5"), proposal("e", 5, "OG5")]);

    expect(groups.map((group) => [group.level, group.workItems.map((item) => [item.workItemId, item.proposals.map((p) => p.id)])])).toEqual([
      [2, [["OG2", ["c"]]]],
      [5, [["IE5", ["a", "d"]], ["OG5", ["e"]]]],
      [null, [["G", ["b"]]]],
    ]);
  });

  it("filters by floor and status", () => {
    const proposals = [proposal("a", 5, "IE5"), proposal("b", 5, "IE5", "aceptado"), proposal("c", null, "G")];

    expect(filterProposals(proposals, { level: "5", discipline: "todos", status: "propuesto" }).map((p) => p.id)).toEqual(["a"]);
    expect(filterProposals(proposals, { level: "null", discipline: "todos", status: "todos" }).map((p) => p.id)).toEqual(["c"]);
  });

  it("describes what was proposed and how", () => {
    expect(describeGenerateResult(result({ created: 30, byRules: 26, byModel: 4, repeated: 2 }))).toBe(
      "Se propusieron 30 criterios: 26 con reglas y 4 con el modelo. 2 ya estaban propuestos o en la partida.",
    );
    expect(describeGenerateResult(result({ created: 1, byRules: 1 }))).toBe("Se propuso 1 criterio: todos con reglas.");
    expect(describeGenerateResult(result({ repeated: 1 }))).toBe("No hay criterios nuevos para proponer. 1 ya estaba propuesto o en la partida.");
  });

  it("the source code is the drawing before the layer", () => {
    expect([sourceCode("ELE-01 · EL-TABL"), sourceCode("ELE-02")]).toEqual(["ELE-01", "ELE-02"]);
  });
});
