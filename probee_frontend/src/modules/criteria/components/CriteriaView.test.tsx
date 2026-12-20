import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import type { CriteriaProposal, Permissions } from "@/types";

import { CriteriaView } from "./CriteriaView";

const sessionState = vi.hoisted(() => ({ permissions: {} as Permissions }));
const dataState = vi.hoisted(() => ({ proposals: [] as unknown[] }));
const dataSource = vi.hoisted(() => ({
  acceptCriteriaProposals: vi.fn(),
  discardCriteriaProposals: vi.fn(),
  updateCriteriaProposal: vi.fn(),
  generateCriteriaProposals: vi.fn(),
}));

vi.mock("@/shared/lib/session", () => ({
  useSession: () => ({ user: { name: "Ana", permissions: sessionState.permissions } }),
}));
vi.mock("@/shared/lib/data-source", () => ({ useDataSource: () => dataSource }));
vi.mock("../hooks", () => ({
  useCriteriaProposals: () => ({ data: dataState.proposals, error: null, isLoading: false, reload: vi.fn() }),
}));

function proposal(overrides: Partial<CriteriaProposal>): CriteriaProposal {
  return {
    id: "CP-1",
    workItemId: "P052",
    workItemName: "Instalaciones embutidas (sanitarias, eléctricas, gas) piso 5",
    edtCode: "4.5.2",
    level: 5,
    sheetId: "L-1",
    text: "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01",
    discipline: "electrica",
    sourceKind: "capa",
    sourceRef: "ELE-01 · EL-TABL",
    method: "reglas",
    status: "propuesto",
    createdAt: "2027-12-15T12:00:00Z",
    createdBy: "Ana",
    reviewedAt: null,
    reviewedBy: null,
    ...overrides,
  };
}

const PROPOSALS = [
  proposal({}),
  proposal({ id: "CP-2", text: "108 centros de alumbrado instalados según ELE-01", sourceRef: "ELE-01 · EL-ALUMB" }),
  proposal({
    id: "CP-3",
    workItemId: "P019",
    workItemName: "Obra gruesa piso 5 (muros + losa)",
    edtCode: "3.15",
    text: "Muros M-1 (20 cm) y M-4 (25 cm) según EST-01",
    discipline: "estructura",
    sourceRef: "EST-01 · E-MURO",
    method: "modelo",
  }),
  proposal({ id: "CP-4", level: 6, workItemId: "P062", edtCode: "4.6.2", workItemName: "Instalaciones embutidas piso 6", text: "Ya revisado", status: "aceptado" }),
];

describe("CriteriaView", () => {
  beforeAll(() => {
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  beforeEach(() => {
    dataState.proposals = PROPOSALS;
    dataSource.acceptCriteriaProposals.mockReset().mockResolvedValue({ proposals: [PROPOSALS[0], PROPOSALS[1]], skipped: 0 });
    dataSource.discardCriteriaProposals.mockReset().mockResolvedValue({ proposals: [PROPOSALS[2]], skipped: 0 });
    dataSource.updateCriteriaProposal.mockReset().mockResolvedValue(PROPOSALS[0]);
  });

  it("without plan read shows a notice", () => {
    sessionState.permissions = { evidence: ["read"] };

    render(<CriteriaView />);

    expect(screen.getByText("Sin permiso para los criterios")).toBeInTheDocument();
  });

  it("groups the proposed criteria by floor and activity with discipline, origin and method", () => {
    sessionState.permissions = { plan: ["read", "write"] };

    render(<CriteriaView />);

    const table = screen.getByRole("table");
    expect(within(table).getByRole("columnheader", { name: "Piso 5" })).toBeInTheDocument();
    expect(within(table).getByRole("rowheader", { name: "4.5.2 · Instalaciones embutidas (sanitarias, eléctricas, gas) piso 5" })).toBeInTheDocument();
    expect(within(table).getByText("ELE-01 · EL-ALUMB")).toBeInTheDocument();
    expect(within(table).getByText("Modelo")).toBeInTheDocument();
    // Por defecto se ven los propuestos: el aceptado del piso 6 queda fuera.
    expect(within(table).queryByText("Ya revisado")).not.toBeInTheDocument();
    expect(screen.getByText("3 de 4 criterios · 3 por revisar")).toBeInTheDocument();
  });

  it("filters by discipline and status", () => {
    sessionState.permissions = { plan: ["read"] };

    render(<CriteriaView />);
    fireEvent.change(screen.getByLabelText("Disciplina"), { target: { value: "estructura" } });

    expect(screen.getByText("Muros M-1 (20 cm) y M-4 (25 cm) según EST-01")).toBeInTheDocument();
    expect(screen.queryByText("108 centros de alumbrado instalados según ELE-01")).not.toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Disciplina"), { target: { value: "todos" } });
    fireEvent.change(screen.getByLabelText("Estado"), { target: { value: "aceptado" } });
    expect(screen.getByText("Ya revisado")).toBeInTheDocument();
  });

  it("accepts the selected criteria in a batch", async () => {
    sessionState.permissions = { plan: ["read", "write"] };

    render(<CriteriaView />);
    fireEvent.click(screen.getByLabelText("Seleccionar «8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01»"));
    fireEvent.click(screen.getByLabelText("Seleccionar «108 centros de alumbrado instalados según ELE-01»"));
    fireEvent.click(screen.getByRole("button", { name: "Aceptar seleccionados" }));

    await waitFor(() => expect(dataSource.acceptCriteriaProposals).toHaveBeenCalledWith(["CP-1", "CP-2"]));
    expect(await screen.findByText("Se aceptaron 2 criterios y quedaron en sus partidas.")).toBeInTheDocument();
  });

  it("selects every visible criterion and discards them in a batch", async () => {
    sessionState.permissions = { plan: ["read", "write"] };

    render(<CriteriaView />);
    fireEvent.click(screen.getByLabelText("Seleccionar todos los criterios visibles"));
    expect(screen.getByText("3 seleccionados")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Descartar seleccionados" }));

    await waitFor(() => expect(dataSource.discardCriteriaProposals).toHaveBeenCalledWith(["CP-1", "CP-2", "CP-3"]));
  });

  it("edits a proposed criterion before accepting it", async () => {
    sessionState.permissions = { plan: ["read", "write"] };

    render(<CriteriaView />);
    fireEvent.click(screen.getByRole("button", { name: "Editar «8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01»" }));
    fireEvent.change(screen.getByLabelText("Criterio"), { target: { value: "Tableros TD-01 a TD-08 rotulados" } });
    fireEvent.click(screen.getByRole("button", { name: "Guardar" }));

    await waitFor(() => expect(dataSource.updateCriteriaProposal).toHaveBeenCalledWith("CP-1", "Tableros TD-01 a TD-08 rotulados"));
  });

  it("without plan write it only shows the criteria, with no actions", () => {
    sessionState.permissions = { plan: ["read"] };

    render(<CriteriaView />);

    expect(screen.getByText("8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01")).toBeInTheDocument();
    expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Aceptar/ })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Proponer criterios/ })).not.toBeInTheDocument();
  });
});
