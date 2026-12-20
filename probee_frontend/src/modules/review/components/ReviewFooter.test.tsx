import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { Evidence } from "@/types";
import type { ReviewDecision } from "../hooks";
import { ReviewFooter } from "./ReviewFooter";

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

function buildDecision(overrides: Partial<ReviewDecision> = {}): ReviewDecision {
  return {
    evidence: buildEvidence(),
    mode: "idle",
    reason: "",
    isSaving: false,
    error: null,
    asksProgress: false,
    progressPct: "",
    setProgressPct: vi.fn(),
    setReason: vi.fn(),
    requestConfirm: vi.fn(),
    requestReject: vi.fn(),
    cancel: vi.fn(),
    confirmWithFlags: vi.fn(),
    submitRejection: vi.fn(),
    reopen: vi.fn(),
    ...overrides,
  };
}

describe("ReviewFooter", () => {
  it("asks for the activity progress before confirming in a partial payment project", () => {
    const decision = buildDecision({ asksProgress: true, progressPct: "50" });

    render(<ReviewFooter decision={decision} />);
    fireEvent.change(screen.getByLabelText(/Avance de la partida/), { target: { value: "60" } });

    expect(screen.getByLabelText(/Avance de la partida/)).toHaveValue("50");
    expect(decision.setProgressPct).toHaveBeenCalledWith("60");
  });

  it("does not ask for the progress in a milestone project", () => {
    render(<ReviewFooter decision={buildDecision()} />);

    expect(screen.queryByLabelText(/Avance de la partida/)).not.toBeInTheDocument();
  });

  it("offers confirm and reject for a pending evidence", () => {
    const decision = buildDecision();

    render(<ReviewFooter decision={decision} />);
    fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
    fireEvent.click(screen.getByRole("button", { name: "Rechazar" }));

    expect(decision.requestConfirm).toHaveBeenCalledTimes(1);
    expect(decision.requestReject).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole("button", { name: "Reabrir" })).not.toBeInTheDocument();
  });

  it("lets the reviewer confirm an observed evidence as «Cumple»", () => {
    const decision = buildDecision({ evidence: buildEvidence({ result: "observado" }) });

    render(<ReviewFooter decision={decision} />);
    fireEvent.click(screen.getByRole("button", { name: "Confirmar como «Cumple»" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirmar como «Observado»" }));

    expect(decision.requestConfirm).toHaveBeenNthCalledWith(1, "cumple");
    expect(decision.requestConfirm).toHaveBeenNthCalledWith(2);
  });

  it("does not offer a different result when the auditor already declared «Cumple»", () => {
    render(<ReviewFooter decision={buildDecision()} />);

    expect(screen.queryByRole("button", { name: /Confirmar como/ })).not.toBeInTheDocument();
  });

  it("offers reopen and the opposite decision for a reviewed evidence", () => {
    const verified = buildDecision({ evidence: buildEvidence({ status: "verificada" }) });

    const { unmount } = render(<ReviewFooter decision={verified} />);

    expect(screen.getByRole("button", { name: "Reabrir" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Rechazar" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Confirmar" })).not.toBeInTheDocument();

    unmount();
    render(<ReviewFooter decision={buildDecision({ evidence: buildEvidence({ status: "rechazada" }) })} />);

    expect(screen.getByRole("button", { name: "Confirmar" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Rechazar" })).not.toBeInTheDocument();
  });

  it("blocks the rejection until there is a reason", () => {
    const { rerender } = render(<ReviewFooter decision={buildDecision({ mode: "rejecting", reason: "  " })} />);

    expect(screen.getByRole("button", { name: "Rechazar evidencia" })).toBeDisabled();
    expect(screen.getByText("Escribe el motivo del rechazo para continuar.")).toBeInTheDocument();

    rerender(<ReviewFooter decision={buildDecision({ mode: "rejecting", reason: "Foto borrosa" })} />);

    expect(screen.getByRole("button", { name: "Rechazar evidencia" })).toBeEnabled();
    expect(screen.getByText("12 / 200")).toBeInTheDocument();
  });

  it("names the flags in the second confirmation", () => {
    const decision = buildDecision({
      mode: "confirming_flags",
      evidence: buildEvidence({ flags: ["fuera_de_zona", "foto_antigua"] }),
    });

    render(<ReviewFooter decision={decision} />);

    expect(screen.getByText(/Fuera de zona, Foto antigua/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Confirmar de todos modos" }));

    expect(decision.confirmWithFlags).toHaveBeenCalledTimes(1);
  });

  it("shows the error while keeping the typed reason", () => {
    render(
      <ReviewFooter
        decision={buildDecision({ mode: "rejecting", reason: "Foto borrosa", error: "No se pudo conectar con el servidor." })}
      />,
    );

    expect(screen.getByRole("alert")).toHaveTextContent("No se pudo conectar con el servidor.");
    expect(screen.getByLabelText("Motivo del rechazo")).toHaveValue("Foto borrosa");
  });
});
