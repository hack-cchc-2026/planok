import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { Evidence } from "@/types";

import { EvidenceReviewNote } from "./EvidenceReviewNote";

describe("EvidenceReviewNote", () => {
  it("shows who reviewed and their company", () => {
    const evidence = {
      status: "verificada",
      reviewedBy: "Inés Inspectora",
      reviewedByCompany: "Inspección técnica demo",
      reviewedAt: "2026-12-19T09:00:00Z",
      rejectionReason: null,
    } as Evidence;

    render(<EvidenceReviewNote evidence={evidence} />);

    expect(screen.getByText(/por Inés Inspectora \(Inspección técnica demo\)/)).toBeTruthy();
  });
});
