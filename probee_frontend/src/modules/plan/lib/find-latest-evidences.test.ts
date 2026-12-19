import type { Evidence } from "@/types";

import { findLatestEvidences } from "./find-latest-evidences";

function buildEvidence(id: string, workItemId: string, registeredAt: string): Evidence {
  return {
    id,
    workItemId,
    auditor: "Nico",
    photos: [],
    result: "cumple",
    criteriaMet: [],
    comment: "",
    flags: [],
    status: "pendiente",
    registeredAt,
    reviewedBy: null,
    reviewedAt: null,
    rejectionReason: null,
  };
}

describe("findLatestEvidences", () => {
  it("keeps the most recently registered evidence per work item", () => {
    const latest = findLatestEvidences([
      buildEvidence("E1", "P01", "2026-12-09T10:00:00Z"),
      buildEvidence("E2", "P01", "2026-12-10T10:00:00Z"),
      buildEvidence("E3", "P02", "2026-12-08T10:00:00Z"),
    ]);

    expect(latest.P01?.id).toBe("E2");
    expect(latest.P02?.id).toBe("E3");
  });
});
