import type { Evidence, WorkItem } from "@/types";

import { buildAlerts } from "./build-alerts";

const WORK_ITEMS: WorkItem[] = [
  { id: "P08", zoneId: "z", name: "Parlantes", weightBp: 700, plannedDate: "2026-12-19", criteria: [] },
  { id: "P03", zoneId: "z", name: "Butacas", weightBp: 1200, plannedDate: "2026-12-15", criteria: [] },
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

describe("buildAlerts", () => {
  it("alerts about pending evidences with flags", () => {
    const alerts = buildAlerts([buildEvidence({ id: "E6", flags: ["foto_repetida"] })], WORK_ITEMS);

    expect(alerts).toEqual([
      {
        id: "E6",
        title: "Foto repetida · Parlantes",
        detail: "Registrada por Dani. Espera revisión.",
      },
    ]);
  });

  it("alerts about pending evidences observed for quality", () => {
    const alerts = buildAlerts(
      [buildEvidence({ id: "E4", workItemId: "P03", result: "observado" })],
      WORK_ITEMS,
    );

    expect(alerts[0]?.title).toBe("Observada por calidad · Butacas");
  });

  it("ignores clean and already reviewed evidences", () => {
    const alerts = buildAlerts(
      [
        buildEvidence({ id: "E1" }),
        buildEvidence({ id: "E2", status: "verificada", flags: ["foto_antigua"] }),
      ],
      WORK_ITEMS,
    );

    expect(alerts).toEqual([]);
  });

  it("orders the newest evidence first", () => {
    const alerts = buildAlerts(
      [
        buildEvidence({ id: "OLD", flags: ["foto_antigua"], registeredAt: "2026-12-17T10:00:00Z" }),
        buildEvidence({ id: "NEW", flags: ["fuera_de_zona"], registeredAt: "2026-12-18T10:00:00Z" }),
      ],
      WORK_ITEMS,
    );

    expect(alerts.map((alert) => alert.id)).toEqual(["NEW", "OLD"]);
  });
});
