import { act, renderHook } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Evidence } from "@/types";
import { useReviewDecision } from "./use-review-decision";

const reviewEvidence = vi.fn();

vi.mock("@/shared/lib/data-source", () => ({
  useDataSource: () => ({ reviewEvidence }),
}));

function buildEvidence(overrides: Partial<Evidence> = {}): Evidence {
  return {
    id: "E5",
    workItemId: "P07",
    auditor: "Gus",
    photos: [],
    result: "cumple",
    criteriaMet: [],
    comment: "",
    flags: [],
    status: "pendiente",
    registeredAt: "2026-12-18T13:05:00Z",
    reviewedBy: null,
    reviewedAt: null,
    rejectionReason: null,
    ...overrides,
  };
}

describe("useReviewDecision", () => {
  beforeEach(() => {
    reviewEvidence.mockReset();
  });

  it("confirms a clean evidence directly", async () => {
    const confirmed = buildEvidence({ status: "verificada", reviewedBy: "Revisor" });
    reviewEvidence.mockResolvedValue(confirmed);
    const { result } = renderHook(() => useReviewDecision(buildEvidence()));

    await act(async () => result.current.requestConfirm());

    expect(reviewEvidence).toHaveBeenCalledWith({
      evidenceId: "E5",
      status: "verificada",
      rejectionReason: undefined,
      progressPct: null,
    });
    expect(result.current.evidence.status).toBe("verificada");
    expect(result.current.mode).toBe("idle");
  });

  it("asks for a second confirmation when the evidence has flags", async () => {
    reviewEvidence.mockResolvedValue(buildEvidence({ status: "verificada" }));
    const { result } = renderHook(() => useReviewDecision(buildEvidence({ flags: ["fuera_de_zona"] })));

    act(() => result.current.requestConfirm());

    expect(reviewEvidence).not.toHaveBeenCalled();
    expect(result.current.mode).toBe("confirming_flags");

    await act(async () => result.current.confirmWithFlags());

    expect(reviewEvidence).toHaveBeenCalledTimes(1);
    expect(result.current.mode).toBe("idle");
  });

  it("does not send a rejection without a reason", () => {
    const { result } = renderHook(() => useReviewDecision(buildEvidence()));

    act(() => result.current.requestReject());
    act(() => result.current.setReason("   "));
    act(() => result.current.submitRejection());

    expect(reviewEvidence).not.toHaveBeenCalled();
    expect(result.current.mode).toBe("rejecting");
  });

  it("sends the trimmed reason when rejecting", async () => {
    reviewEvidence.mockResolvedValue(buildEvidence({ status: "rechazada", rejectionReason: "Foto borrosa" }));
    const { result } = renderHook(() => useReviewDecision(buildEvidence()));

    act(() => result.current.requestReject());
    act(() => result.current.setReason("  Foto borrosa  "));
    await act(async () => result.current.submitRejection());

    expect(reviewEvidence).toHaveBeenCalledWith({
      evidenceId: "E5",
      status: "rechazada",
      rejectionReason: "Foto borrosa",
      progressPct: null,
    });
    expect(result.current.evidence.status).toBe("rechazada");
    expect(result.current.reason).toBe("");
  });

  it("keeps the error, the mode and the typed reason when the request fails", async () => {
    reviewEvidence.mockRejectedValue(new Error("No se pudo conectar con el servidor."));
    const { result } = renderHook(() => useReviewDecision(buildEvidence()));

    act(() => result.current.requestReject());
    act(() => result.current.setReason("Foto borrosa"));
    await act(async () => result.current.submitRejection());

    expect(result.current.error).toBe("No se pudo conectar con el servidor.");
    expect(result.current.mode).toBe("rejecting");
    expect(result.current.reason).toBe("Foto borrosa");
    expect(result.current.evidence.status).toBe("pendiente");
  });

  it("reopens a reviewed evidence", async () => {
    reviewEvidence.mockResolvedValue(buildEvidence());
    const { result } = renderHook(() =>
      useReviewDecision(buildEvidence({ status: "verificada", reviewedBy: "Revisor" })),
    );

    await act(async () => result.current.reopen());

    expect(reviewEvidence).toHaveBeenCalledWith({
      evidenceId: "E5",
      status: "pendiente",
      rejectionReason: undefined,
      progressPct: null,
    });
    expect(result.current.evidence.status).toBe("pendiente");
  });

  it("sends the activity progress when confirming in a partial payment project", async () => {
    reviewEvidence.mockResolvedValue(buildEvidence({ status: "verificada", progressPct: 50 }));
    const { result } = renderHook(() => useReviewDecision(buildEvidence(), true));

    act(() => result.current.setProgressPct("50"));
    await act(async () => result.current.requestConfirm());

    expect(reviewEvidence).toHaveBeenCalledWith(expect.objectContaining({ status: "verificada", progressPct: 50 }));
  });

  it("does not confirm with a progress over 100", async () => {
    const { result } = renderHook(() => useReviewDecision(buildEvidence(), true));

    act(() => result.current.setProgressPct("140"));
    await act(async () => result.current.requestConfirm());

    expect(reviewEvidence).not.toHaveBeenCalled();
    expect(result.current.error).toMatch(/0 a 100/);
  });
});
