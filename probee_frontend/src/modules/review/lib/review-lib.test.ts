import { describe, expect, it } from "vitest";
import type { Evidence, WorkItem } from "@/types";
import {
  filterReviewEvidences,
  isRejectionReasonValid,
  normalizeRejectionReason,
  REJECTION_REASON_MAX_LENGTH,
  sortEvidencesForReview,
  type ReviewFilters,
} from ".";

function buildEvidence(overrides: Partial<Evidence>): Evidence {
  return {
    id: "E1",
    workItemId: "P01",
    auditor: "Nico",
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

function buildWorkItem(overrides: Partial<WorkItem>): WorkItem {
  return {
    id: "P01",
    zoneId: "Z1",
    name: "Instalación eléctrica",
    weightBp: 500,
    plannedDate: "2026-12-20",
    criteria: [],
    ...overrides,
  };
}

describe("isRejectionReasonValid", () => {
  it("rejects empty and whitespace-only reasons", () => {
    expect(isRejectionReasonValid("")).toBe(false);
    expect(isRejectionReasonValid("   \n ")).toBe(false);
  });

  it("accepts a reason up to the limit after trimming", () => {
    expect(isRejectionReasonValid("Foto borrosa")).toBe(true);
    expect(isRejectionReasonValid(`  ${"a".repeat(REJECTION_REASON_MAX_LENGTH)}  `)).toBe(true);
  });

  it("rejects a reason over the limit", () => {
    expect(isRejectionReasonValid("a".repeat(REJECTION_REASON_MAX_LENGTH + 1))).toBe(false);
  });
});

describe("normalizeRejectionReason", () => {
  it("trims the reason", () => {
    expect(normalizeRejectionReason("  Foto borrosa \n")).toBe("Foto borrosa");
  });
});

describe("sortEvidencesForReview", () => {
  const clean = buildEvidence({ id: "E1", registeredAt: "2026-12-18T09:00:00Z" });
  const olderFlagged = buildEvidence({
    id: "E2",
    flags: ["fuera_de_zona"],
    registeredAt: "2026-12-18T10:00:00Z",
  });
  const newerFlagged = buildEvidence({
    id: "E3",
    flags: ["foto_antigua"],
    registeredAt: "2026-12-18T12:00:00Z",
  });
  const newerClean = buildEvidence({ id: "E4", registeredAt: "2026-12-18T13:00:00Z" });
  const evidences = [newerClean, newerFlagged, clean, olderFlagged];

  it("puts flagged evidences first, then oldest to newest", () => {
    const ids = sortEvidencesForReview(evidences, "flagged_first").map((evidence) => evidence.id);

    expect(ids).toEqual(["E2", "E3", "E1", "E4"]);
  });

  it("sorts oldest first ignoring flags", () => {
    const ids = sortEvidencesForReview(evidences, "oldest").map((evidence) => evidence.id);

    expect(ids).toEqual(["E1", "E2", "E3", "E4"]);
  });

  it("sorts newest first ignoring flags", () => {
    const ids = sortEvidencesForReview(evidences, "newest").map((evidence) => evidence.id);

    expect(ids).toEqual(["E4", "E3", "E2", "E1"]);
  });

  it("breaks ties by id and does not mutate the input", () => {
    const first = buildEvidence({ id: "E9" });
    const second = buildEvidence({ id: "E8" });
    const input = [first, second];

    expect(sortEvidencesForReview(input, "oldest").map((evidence) => evidence.id)).toEqual(["E8", "E9"]);
    expect(input).toEqual([first, second]);
  });
});

describe("filterReviewEvidences", () => {
  const workItemsById = new Map<string, WorkItem>([
    ["P01", buildWorkItem({ id: "P01", zoneId: "Z1", name: "Instalación eléctrica" })],
    ["P02", buildWorkItem({ id: "P02", zoneId: "Z2", name: "Pintura de muros" })],
  ]);
  const pending = buildEvidence({ id: "E1", workItemId: "P01", auditor: "Nico" });
  const verified = buildEvidence({ id: "E2", workItemId: "P02", auditor: "Gus", status: "verificada" });
  const otherPending = buildEvidence({ id: "E3", workItemId: "P02", auditor: "Dani" });
  const evidences = [pending, verified, otherPending];
  const baseFilters: ReviewFilters = { query: "", zoneId: null, status: "pendiente" };

  it("keeps only the requested status", () => {
    expect(filterReviewEvidences(evidences, workItemsById, baseFilters)).toEqual([pending, otherPending]);
    expect(
      filterReviewEvidences(evidences, workItemsById, { ...baseFilters, status: "verificada" }),
    ).toEqual([verified]);
    expect(
      filterReviewEvidences(evidences, workItemsById, { ...baseFilters, status: "rechazada" }),
    ).toEqual([]);
  });

  it("filters by zone", () => {
    expect(
      filterReviewEvidences(evidences, workItemsById, { ...baseFilters, zoneId: "Z2" }),
    ).toEqual([otherPending]);
  });

  it("searches by work item code, name and auditor ignoring accents and case", () => {
    expect(
      filterReviewEvidences(evidences, workItemsById, { ...baseFilters, query: "electrica" }),
    ).toEqual([pending]);
    expect(
      filterReviewEvidences(evidences, workItemsById, { ...baseFilters, query: "p02" }),
    ).toEqual([otherPending]);
    expect(
      filterReviewEvidences(evidences, workItemsById, { ...baseFilters, query: " DANI " }),
    ).toEqual([otherPending]);
  });
});
