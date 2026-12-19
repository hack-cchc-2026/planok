import type { Dashboard, Evidence, WorkItem } from "@/types";

import { buildFindings } from "./build-findings";

const WORK_ITEMS: WorkItem[] = [
  { id: "P03", zoneId: "z", name: "Butacas", weightBp: 1200, plannedDate: "2026-12-15", criteria: ["a", "b", "c"] },
  { id: "P08", zoneId: "z", name: "Parlantes", weightBp: 700, plannedDate: "2026-12-19", criteria: ["a"] },
];

function buildEvidence(overrides: Partial<Evidence>): Evidence {
  return {
    id: "E1",
    workItemId: "P08",
    auditor: "Dani",
    photos: [],
    result: "cumple",
    criteriaMet: [],
    comment: "",
    flags: [],
    status: "pendiente",
    registeredAt: "2026-12-18T10:00:00Z",
    reviewedBy: null,
    reviewedAt: null,
    rejectionReason: null,
    ...overrides,
  };
}

const DASHBOARD: Dashboard = {
  actualProgress: 27,
  plannedProgress: 59,
  deviationPoints: -32,
  deviationDays: 1.2,
  curve: [],
  statuses: {},
  statusNotes: {},
  lateWorkItems: [
    { workItemId: "P04", zoneId: "z", name: "Luminarias", plannedDate: "2026-12-16", daysLate: 2 },
  ],
};

describe("buildFindings", () => {
  it("creates one finding per flag", () => {
    const findings = buildFindings(
      [buildEvidence({ id: "E6", flags: ["foto_repetida"] })],
      WORK_ITEMS,
      { ...DASHBOARD, lateWorkItems: [] },
    );

    expect(findings).toHaveLength(1);
    expect(findings[0]?.title).toBe("Foto repetida en Parlantes");
  });

  it("flags pending evidences observed for quality", () => {
    const findings = buildFindings(
      [buildEvidence({ id: "E4", workItemId: "P03", result: "observado", criteriaMet: ["a"] })],
      WORK_ITEMS,
      { ...DASHBOARD, lateWorkItems: [] },
    );

    expect(findings[0]).toMatchObject({
      kind: "observed",
      detail: "Cumple 1 de 3 criterios.",
    });
  });

  it("adds a finding for each late work item", () => {
    const findings = buildFindings([], WORK_ITEMS, DASHBOARD);

    expect(findings).toEqual([
      {
        id: "P04-late",
        kind: "late",
        title: "Sin evidencia: Luminarias",
        detail: "Debía estar lista hace 2 días.",
      },
    ]);
  });
});
