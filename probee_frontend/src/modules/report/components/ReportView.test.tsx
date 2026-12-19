import { render, screen, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import reportFixture from "@/shared/lib/data-source/fixtures/report.json";
import type { BackingEvidence, Permissions, Report } from "@/types";

import { ReportView } from "./ReportView";

const reload = vi.fn();
const reportState = vi.hoisted(() => ({
  value: { data: null, error: null, isLoading: false } as {
    data: unknown;
    error: string | null;
    isLoading: boolean;
  },
}));
const sessionState = vi.hoisted(() => ({ user: null as { name: string; permissions: Permissions } | null }));

vi.mock("../hooks", () => ({
  useReportData: () => ({ ...reportState.value, reload }),
}));

vi.mock("@/shared/lib/session", () => ({
  useSession: () => ({ user: sessionState.user }),
}));

const report = reportFixture as Report;

const BASE_BACKING: BackingEvidence = {
  evidenceId: "E-base",
  workItemId: "P-base",
  workItemName: "Partida base",
  zoneId: "z-access",
  photoUrl: "/seed-photos/E1.svg",
  reviewedBy: "Dani",
  verifiedAt: "2026-12-10T12:00:00Z",
};

function showReport(overrides: Partial<Report> = {}) {
  reportState.value = { data: { ...report, ...overrides }, error: null, isLoading: false };
}

describe("ReportView", () => {
  beforeEach(() => {
    reload.mockReset();
    sessionState.user = { name: "Ana", permissions: { dashboard: ["read"], report: ["read"] } };
    showReport();
  });

  it("shows the loading skeleton while the report loads", () => {
    reportState.value = { data: null, error: null, isLoading: true };

    render(<ReportView />);

    expect(screen.getByRole("status", { name: "Cargando" })).toBeInTheDocument();
  });

  it("shows the error with a retry action", () => {
    reportState.value = { data: null, error: "Sin conexión", isLoading: false };

    render(<ReportView />);
    screen.getByRole("button", { name: "Reintentar" }).click();

    expect(screen.getByText("Sin conexión")).toBeInTheDocument();
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it("shows the empty state when the project has no work items", () => {
    showReport({
      statusCounts: { cumplida: 0, observada: 0, en_revision: 0, atrasada: 0, pendiente: 0 },
    });

    render(<ReportView />);

    expect(screen.getByText("Sin partidas para informar")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Imprimir" })).not.toBeInTheDocument();
  });

  it("shows a notice without the report permission and no report", () => {
    sessionState.user = { name: "Gus", permissions: { evidence: ["read", "write"] } };

    render(<ReportView />);

    expect(screen.getByText("Sin permiso para el informe")).toBeInTheDocument();
    expect(screen.queryByRole("heading", { level: 1 })).not.toBeInTheDocument();
  });

  it("shows the plan against real progress, the curve, the zones and the status counts on page one", () => {
    render(<ReportView />);

    const pageOne = screen.getByRole("article", { name: "Página 1: resumen" });

    expect(within(pageOne).getByRole("heading", { level: 1 })).toHaveTextContent(report.projectName);
    expect(within(pageOne).getByText("La obra va 32 puntos bajo el plan.")).toBeInTheDocument();
    expect(within(pageOne).getByText("-32 pts")).toBeInTheDocument();
    expect(within(pageOne).getByText("1,2 d")).toBeInTheDocument();
    expect(within(pageOne).getByRole("img", { name: /Curva de avance acumulado/ })).toBeInTheDocument();
    expect(within(pageOne).getByRole("progressbar", { name: "Avance de Acceso" })).toBeInTheDocument();
    expect(within(pageOne).getByText("Partidas por estado")).toBeInTheDocument();
    expect(within(pageOne).getByText("Mandante de ejemplo")).toBeInTheDocument();
  });

  it("shows late items, findings and backing evidence on page two", () => {
    render(<ReportView />);

    const pageTwo = screen.getByRole("article", { name: "Página 2: respaldo" });

    expect(within(pageTwo).getByText("Partidas atrasadas")).toBeInTheDocument();
    expect(within(pageTwo).getByText("Hallazgos")).toBeInTheDocument();
    expect(within(pageTwo).getByText("Evidencia de respaldo")).toBeInTheDocument();
    expect(within(pageTwo).getByText(/se calculó con los datos al momento de generarlo/)).toBeInTheDocument();
  });

  it("marks a late work item that is also in review", () => {
    render(<ReportView />);

    const pageTwo = screen.getByRole("article", { name: "Página 2: respaldo" });
    const lateItem = within(pageTwo).getByText("Butacas de las filas A a F").closest("li");

    expect(lateItem).not.toBeNull();
    expect(within(lateItem as HTMLElement).getByText("Atrasada · en revisión")).toBeInTheDocument();
  });

  it("gives a thumbnail to the four most recent backing evidences and lists the rest", () => {
    const extraBackings = ["P90", "P91", "P92"].map((workItemId, index) => ({
      ...BASE_BACKING,
      evidenceId: `E-${workItemId}`,
      workItemId,
      workItemName: `Partida ${workItemId}`,
      verifiedAt: `2026-12-0${index + 1}T12:00:00Z`,
    }));
    showReport({ backingEvidences: [...report.backingEvidences, ...extraBackings] });

    render(<ReportView />);

    expect(screen.getAllByRole("img", { name: /^Foto de evidencia de/ })).toHaveLength(4);
    expect(screen.getByText("Partida P90")).toBeInTheDocument();
    expect(screen.queryByRole("img", { name: "Foto de evidencia de Partida P90" })).not.toBeInTheDocument();
  });

  it("opens the print dialog from the print button", () => {
    const print = vi.spyOn(window, "print").mockImplementation(() => undefined);

    render(<ReportView />);
    screen.getByRole("button", { name: "Imprimir" }).click();

    expect(print).toHaveBeenCalledTimes(1);
    print.mockRestore();
  });

  it("keeps the report available for the reviewer", () => {
    sessionState.user = { name: "Rita", permissions: { review: ["read", "approve"], report: ["read"] } };

    render(<ReportView />);

    expect(screen.getByRole("button", { name: "Imprimir" })).toBeInTheDocument();
  });

  it("shows the report header only when printing", () => {
    render(<ReportView />);
    const header = screen.getByRole("heading", { level: 1 }).closest("header");
    expect(header).toHaveClass("hidden", "print:flex");
  });
  it("hides the toolbar and starts page two on a new sheet when printing", () => {
    render(<ReportView />);

    const toolbar = screen.getByRole("button", { name: "Imprimir" }).parentElement;
    expect(toolbar).toHaveClass("print:hidden");
    expect(screen.getByRole("article", { name: "Página 2: respaldo" })).toHaveClass("print:break-before-page");
    expect(screen.getByRole("article", { name: "Página 1: resumen" })).not.toHaveClass("print:break-before-page");
  });
});
