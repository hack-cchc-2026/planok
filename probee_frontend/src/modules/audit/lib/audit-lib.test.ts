import { describe, expect, it } from "vitest";

import type { WorkItem, Zone } from "@/types";

import { canSubmitEvidence, resolveCriteriaForResult, toggleCriterion } from "./audit-form-rules";
import { calculateTargetSize } from "./calculate-target-size";
import { computeSha256 } from "./compute-sha256";
import { groupWorkItemsByZone } from "./group-work-items-by-zone";
import { resolveCapturedAt } from "./resolve-captured-at";

const NOW = new Date("2026-12-19T12:00:00Z");

describe("resolveCapturedAt", () => {
  it("keeps a plausible lastModified", () => {
    const lastModified = Date.parse("2026-12-18T10:00:00Z");

    expect(resolveCapturedAt(lastModified, NOW)).toBe("2026-12-18T10:00:00.000Z");
  });

  it("falls back to now when lastModified is in the future", () => {
    const lastModified = Date.parse("2027-01-01T00:00:00Z");

    expect(resolveCapturedAt(lastModified, NOW)).toBe(NOW.toISOString());
  });

  it("falls back to now when lastModified is before the year 2000", () => {
    expect(resolveCapturedAt(0, NOW)).toBe(NOW.toISOString());
  });

  it("falls back to now when lastModified is not finite", () => {
    expect(resolveCapturedAt(Number.NaN, NOW)).toBe(NOW.toISOString());
  });
});

describe("calculateTargetSize", () => {
  it("keeps images that already fit", () => {
    expect(calculateTargetSize(1200, 800, 1600)).toEqual({ width: 1200, height: 800 });
  });

  it("scales a landscape image by its long side", () => {
    expect(calculateTargetSize(4000, 3000, 1600)).toEqual({ width: 1600, height: 1200 });
  });

  it("scales a portrait image by its long side", () => {
    expect(calculateTargetSize(3000, 4000, 1600)).toEqual({ width: 1200, height: 1600 });
  });
});

describe("computeSha256", () => {
  it("matches the known digest of abc", async () => {
    const bytes = new TextEncoder().encode("abc");
    const blob = { arrayBuffer: async () => bytes.buffer } as Blob;
    const digest = await computeSha256(blob);

    expect(digest).toBe("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
  });
});

describe("audit form rules", () => {
  it("requires at least one photo and a result", () => {
    expect(canSubmitEvidence({ photoCount: 0, result: "cumple", isBusy: false })).toBe(false);
    expect(canSubmitEvidence({ photoCount: 1, result: null, isBusy: false })).toBe(false);
    expect(canSubmitEvidence({ photoCount: 1, result: "cumple", isBusy: false })).toBe(true);
  });

  it("blocks submit while busy or above the photo limit", () => {
    expect(canSubmitEvidence({ photoCount: 1, result: "cumple", isBusy: true })).toBe(false);
    expect(canSubmitEvidence({ photoCount: 4, result: "cumple", isBusy: false })).toBe(false);
  });

  it("checks every criterion on cumple, none on no_ejecutado and keeps them on observado", () => {
    const all = ["a", "b"];

    expect(resolveCriteriaForResult("cumple", all, [])).toEqual(all);
    expect(resolveCriteriaForResult("no_ejecutado", all, all)).toEqual([]);
    expect(resolveCriteriaForResult("observado", all, ["a"])).toEqual(["a"]);
  });

  it("toggles a criterion", () => {
    expect(toggleCriterion(["a"], "b")).toEqual(["a", "b"]);
    expect(toggleCriterion(["a", "b"], "a")).toEqual(["b"]);
  });
});

describe("groupWorkItemsByZone", () => {
  const zones = [
    { id: "z1", name: "Acceso" },
    { id: "z2", name: "Sala" },
  ] as Zone[];
  const workItems = [
    { id: "P01", zoneId: "z1", name: "Puertas" },
    { id: "P02", zoneId: "z2", name: "Pintura" },
  ] as WorkItem[];

  it("groups by zone", () => {
    expect(groupWorkItemsByZone(zones, workItems, "").map((group) => group.zone.id)).toEqual(["z1", "z2"]);
  });

  it("filters ignoring accents and case and drops empty zones", () => {
    const groups = groupWorkItemsByZone(zones, workItems, "PINTÚRA");

    expect(groups).toHaveLength(1);
    expect(groups[0]?.workItems[0]?.id).toBe("P02");
  });
});
