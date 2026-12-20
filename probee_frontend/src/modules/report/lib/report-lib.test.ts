import { describe, expect, it } from "vitest";

import type { BackingEvidence, Report } from "@/types";

import {
  buildCurveGeometry,
  buildStatusEntries,
  describeCurve,
  describeDeviation,
  describeFinding,
  describeZoneTone,
  describeVerification,
  formatDaysLate,
  formatDeviationPoints,
  isReportEmpty,
  splitBackingEvidences,
  THUMBNAIL_LIMIT,
} from "./index";

function buildBacking(workItemId: string, verifiedAt: string): BackingEvidence {
  return {
    evidenceId: `E-${workItemId}`,
    workItemId,
    workItemName: `Partida ${workItemId}`,
    zoneId: "z-access",
    photoUrl: `/seed-photos/${workItemId}.svg`,
    reviewedBy: "Dani",
    verifiedAt,
  };
}

describe("splitBackingEvidences", () => {
  it("orders the evidences from the newest to the oldest", () => {
    const { withThumbnail } = splitBackingEvidences([
      buildBacking("P01", "2026-12-10T12:00:00Z"),
      buildBacking("P05", "2026-12-14T12:00:00Z"),
      buildBacking("P13", "2026-12-12T12:00:00Z"),
    ]);

    expect(withThumbnail.map((backing) => backing.workItemId)).toEqual(["P05", "P13", "P01"]);
  });

  it("gives a thumbnail to the newest four and lists the rest", () => {
    const evidences = ["P01", "P02", "P03", "P04", "P05", "P06"].map((workItemId, index) =>
      buildBacking(workItemId, `2026-12-1${index}T12:00:00Z`),
    );

    const { withThumbnail, listed } = splitBackingEvidences(evidences);

    expect(THUMBNAIL_LIMIT).toBe(4);
    expect(withThumbnail.map((backing) => backing.workItemId)).toEqual(["P06", "P05", "P04", "P03"]);
    expect(listed.map((backing) => backing.workItemId)).toEqual(["P02", "P01"]);
  });

  it("does not change the received array", () => {
    const evidences = [
      buildBacking("P01", "2026-12-10T12:00:00Z"),
      buildBacking("P05", "2026-12-14T12:00:00Z"),
    ];

    splitBackingEvidences(evidences);

    expect(evidences.map((backing) => backing.workItemId)).toEqual(["P01", "P05"]);
  });

  it("returns empty groups without evidences", () => {
    expect(splitBackingEvidences([])).toEqual({ withThumbnail: [], listed: [] });
  });
});

describe("formatDeviationPoints", () => {
  it("keeps the minus sign for a delay", () => {
    expect(formatDeviationPoints(-32)).toBe("-32 pts");
  });

  it("adds the plus sign for an advance", () => {
    expect(formatDeviationPoints(4)).toBe("+4 pts");
  });

  it("shows zero without sign", () => {
    expect(formatDeviationPoints(0)).toBe("0 pts");
  });
});

describe("describeDeviation", () => {
  it("states the points below the plan", () => {
    expect(describeDeviation(-32)).toBe("La obra va 32 puntos bajo el plan.");
  });

  it("states the points above the plan", () => {
    expect(describeDeviation(5)).toBe("La obra va 5 puntos sobre el plan.");
  });

  it("states that the work follows the plan", () => {
    expect(describeDeviation(0)).toBe("La obra va según el plan.");
  });
});

describe("buildStatusEntries", () => {
  it("orders the statuses and keeps the zero counts", () => {
    const entries = buildStatusEntries({
      cumplida: 3,
      observada: 0,
      en_revision: 3,
      atrasada: 4,
      pendiente: 5,
    });

    expect(entries.map((entry) => entry.status)).toEqual([
      "cumplida",
      "en_revision",
      "observada",
      "atrasada",
      "pendiente",
    ]);
    expect(entries.map((entry) => entry.count)).toEqual([3, 3, 0, 4, 5]);
  });
});

describe("isReportEmpty", () => {
  const counts = { cumplida: 0, observada: 0, en_revision: 0, atrasada: 0, pendiente: 0 };

  it("is empty when there are no work items", () => {
    expect(isReportEmpty({ statusCounts: counts } as Report)).toBe(true);
  });

  it("is not empty with at least one work item", () => {
    expect(isReportEmpty({ statusCounts: { ...counts, pendiente: 1 } } as Report)).toBe(false);
  });
});

describe("buildCurveGeometry", () => {
  const curve = [
    { day: "2026-12-10", planned: 0, actual: 0 },
    { day: "2026-12-12", planned: 50, actual: 20 },
    { day: "2026-12-14", planned: 100, actual: 40 },
  ];

  it("places the days by date and the percentages from the bottom", () => {
    const geometry = buildCurveGeometry(curve, "2026-12-14");

    expect(geometry.plannedPath).toBe("M0.00 100.00 L50.00 50.00 L100.00 0.00");
    expect(geometry.actualPath).toBe("M0.00 100.00 L50.00 80.00 L100.00 60.00");
  });

  it("closes the real area down to the baseline", () => {
    const geometry = buildCurveGeometry(curve, "2026-12-14");

    expect(geometry.actualAreaPath).toBe("M0.00 100.00 L50.00 80.00 L100.00 60.00 L100.00 100.00 L0.00 100.00 Z");
  });

  it("stops the real line at the simulated today", () => {
    const geometry = buildCurveGeometry(curve, "2026-12-12");

    expect(geometry.actualPath).toBe("M0.00 100.00 L50.00 80.00");
    expect(geometry.todayPosition).toBe(50);
  });

  it("keeps the proportion when the days are not consecutive", () => {
    const geometry = buildCurveGeometry(
      [
        { day: "2026-12-10", planned: 10, actual: 10 },
        { day: "2026-12-11", planned: 20, actual: 20 },
        { day: "2026-12-14", planned: 40, actual: 40 },
      ],
      "2026-12-14",
    );

    expect(geometry.plannedPath).toBe("M0.00 90.00 L25.00 80.00 L100.00 60.00");
  });

  it("labels the first day, today and the last day without overlapping", () => {
    const geometry = buildCurveGeometry(curve, "2026-12-12");

    expect(geometry.ticks).toEqual([
      { position: 0, day: "2026-12-10", align: "start" },
      { position: 50, day: "2026-12-12", align: "center" },
      { position: 100, day: "2026-12-14", align: "end" },
    ]);
  });

  it("omits the label of today when it is next to an end", () => {
    const geometry = buildCurveGeometry(curve, "2026-12-14");

    expect(geometry.ticks.map((tick) => tick.day)).toEqual(["2026-12-10", "2026-12-14"]);
  });

  it("has no today marker when it is outside the curve", () => {
    expect(buildCurveGeometry(curve, "2026-12-30").todayPosition).toBeNull();
  });

  it("returns an empty geometry without points", () => {
    expect(buildCurveGeometry([], "2026-12-14")).toEqual({
      plannedPath: "",
      actualPath: "",
      actualAreaPath: "",
      todayPosition: null,
      ticks: [],
    });
  });
});

describe("describeFinding", () => {
  it("names the flag and the work item for a warning", () => {
    const finding = {
      kind: "advertencia" as const,
      evidenceId: "E5",
      workItemId: "P07",
      workItemName: "Pantalla o proyector",
      flag: "fuera_de_zona" as const,
      explanation: "Se tomó lejos de la obra.",
    };

    expect(describeFinding(finding)).toBe("Fuera de zona en Pantalla o proyector");
  });

  it("names the quality observation for an observed evidence", () => {
    const finding = {
      kind: "observada" as const,
      evidenceId: "E4",
      workItemId: "P03",
      workItemName: "Butacas de las filas A a F",
      flag: null,
      explanation: "Cumple 1 de 3 criterios.",
    };

    expect(describeFinding(finding)).toBe("Observada por calidad: Butacas de las filas A a F");
  });
});

describe("formatDaysLate", () => {
  it("uses the singular for one day", () => {
    expect(formatDaysLate(1)).toBe("1 día");
  });

  it("uses the plural for several days", () => {
    expect(formatDaysLate(2)).toBe("2 días");
  });
});

describe("describeVerification", () => {
  it("names the reviewer and the date", () => {
    const text = describeVerification(buildBacking("P05", "2026-12-14T15:00:00Z"));

    expect(text).toMatch(/^Verificada por Dani el 14 dic/);
  });

  it("adds the reviewer's company when it is known", () => {
    const text = describeVerification({ ...buildBacking("P05", "2026-12-14T15:00:00Z"), reviewedByCompany: "Inspección técnica demo" });

    expect(text).toMatch(/^Verificada por Dani \(Inspección técnica demo\) el 14 dic/);
  });

  it("omits the reviewer when there is none", () => {
    const text = describeVerification({ ...buildBacking("P05", "2026-12-14T15:00:00Z"), reviewedBy: null });

    expect(text).toMatch(/^Verificada el 14 dic/);
  });
});

describe("describeCurve", () => {
  const curve = [
    { day: "2026-12-10", planned: 10, actual: 8 },
    { day: "2026-12-12", planned: 50, actual: 20 },
    { day: "2026-12-14", planned: 100, actual: 40 },
  ];

  it("states the final plan and the real progress up to today", () => {
    expect(describeCurve(curve, "2026-12-12")).toBe(
      "Curva de avance acumulado. Plan final 100 % y real a la fecha 20 %.",
    );
  });

  it("falls back to zero without points", () => {
    expect(describeCurve([], "2026-12-12")).toBe(
      "Curva de avance acumulado. Plan final 0 % y real a la fecha 0 %.",
    );
  });
});

describe("describeZoneTone", () => {
  const zone = { zoneId: "z-stalls", name: "Platea", plannedPct: 100, actualPct: 26, lateCount: 0, tone: "verde" as const };

  it("names the tone without late items", () => {
    expect(describeZoneTone(zone)).toBe("· Con avance");
  });

  it("adds the singular late count", () => {
    expect(describeZoneTone({ ...zone, tone: "rojo", lateCount: 1 })).toBe("· Con atraso, 1 atrasada");
  });

  it("adds the plural late count", () => {
    expect(describeZoneTone({ ...zone, tone: "rojo", lateCount: 2 })).toBe("· Con atraso, 2 atrasadas");
  });
});
