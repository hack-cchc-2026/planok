import { fireEvent, render, screen, within } from "@testing-library/react";
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import type { PaymentStatement, PaymentStatementLine, PaymentStatementSummary, Permissions } from "@/types";

import { PaymentsView } from "./PaymentsView";

const sessionState = vi.hoisted(() => ({ permissions: {} as Permissions }));
const dataState = vi.hoisted(() => ({
  statements: [] as unknown[],
  statement: null as unknown,
}));
const dataSource = vi.hoisted(() => ({
  createPaymentStatement: vi.fn(),
  submitPaymentStatement: vi.fn(),
  reviewPaymentStatement: vi.fn(),
  recalculatePaymentStatement: vi.fn(),
  updateDeclaredProgress: vi.fn(),
}));

vi.mock("@/shared/lib/session", () => ({
  useSession: () => ({ user: { name: "Ana", permissions: sessionState.permissions } }),
}));
vi.mock("@/shared/lib/data-source", () => ({ useDataSource: () => dataSource }));
vi.mock("@/shared/lib/project-selection", () => ({
  useProjectSelectionContext: () => ({ selectedProject: { id: "mirador", status: "activo", today: "2027-12-15" } }),
}));
vi.mock("@/shared/ui/toast", () => ({ useToast: () => ({ showToast: vi.fn() }) }));
vi.mock("../hooks", () => ({
  usePaymentStatements: () => ({ data: dataState.statements, error: null, isLoading: false, reload: vi.fn() }),
  usePaymentStatement: () => ({ data: dataState.statement, error: null, isLoading: false, reload: vi.fn() }),
}));

function line(overrides: Partial<PaymentStatementLine>): PaymentStatementLine {
  return {
    workItemId: "I11",
    edtCode: "1.1",
    chapter: "OBRAS PROVISORIAS",
    name: "Instalación de faenas",
    level: null,
    weightBp: 272,
    contractedAmount: 5300.92,
    declaredPct: 100,
    verifiedPct: 100,
    accumulatedAmount: 5300.92,
    previousAmount: 0,
    periodAmount: 5300.92,
    pendingAmount: 0,
    evidenceIds: ["E-1"],
    ...overrides,
  };
}

function statement(overrides: Partial<PaymentStatement> = {}): PaymentStatement {
  return {
    id: "EP-1",
    number: 1,
    cutoffDate: "2027-12-15",
    status: "borrador",
    paymentMode: "hito",
    currency: "UF",
    totals: {
      contractedDirectCost: 194886.81,
      declaredDirectCost: 12628.66,
      verifiedDirectCost: 5300.92,
      pendingDirectCost: 7322.28,
      previousDirectCost: 0,
      periodDirectCost: 5300.92,
      overhead: 689.12,
      profit: 371.06,
      net: 6361.1,
      retention: 318.06,
      vat: 1208.61,
      totalToPay: 7251.65,
      verifiedPct: 2.72,
      declaredPct: 6.48,
    },
    totalsClp: {
      periodDirectCost: 217337720,
      overhead: 28253920,
      profit: 15213460,
      net: 260805100,
      retention: 13040460,
      vat: 49553010,
      totalToPay: 297317650,
    },
    preparedAt: "2027-12-15T12:00:00Z",
    preparedBy: "Dani",
    submittedAt: null,
    submittedBy: null,
    reviewedAt: null,
    reviewedBy: null,
    reviewComment: null,
    projectId: "mirador",
    projectName: "Edificio Mirador Los Aromos",
    ownerName: "Inmobiliaria Los Aromos",
    contractorName: "Constructora Andes",
    contractMode: "Suma alzada",
    ufValue: 41000,
    overheadPct: 13,
    profitPct: 7,
    retentionPct: 5,
    vatPct: 19,
    warnings: [],
    lines: [
      line({}),
      line({
        workItemId: "I12",
        edtCode: "1.2",
        name: "Empalmes provisorios",
        level: 2,
        contractedAmount: 7054.9,
        verifiedPct: 0,
        accumulatedAmount: 0,
        periodAmount: 0,
        pendingAmount: 7054.9,
        evidenceIds: [],
      }),
    ],
    ...overrides,
  };
}

function show(detail: PaymentStatement) {
  const summary: PaymentStatementSummary = detail;
  dataState.statements = [summary];
  dataState.statement = detail;
}

describe("PaymentsView", () => {
  beforeAll(() => {
    // jsdom no trae matchMedia; las modales la usan para el modo móvil.
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  beforeEach(() => {
    show(statement());
  });

  it("without budget read shows a notice and no amounts", () => {
    sessionState.permissions = { plan: ["read"], evidence: ["read", "write"] };

    render(<PaymentsView />);

    expect(screen.getByText("Sin permiso para los estados de pago")).toBeInTheDocument();
    expect(screen.queryByText(/7\.251,65/)).not.toBeInTheDocument();
  });

  it("shows the list with number, cutoff, status and total in UF and pesos", () => {
    sessionState.permissions = { budget: ["read"] };

    render(<PaymentsView />);

    const list = screen.getByRole("list", { name: "Estados de pago del proyecto" });
    expect(within(list).getByText("N° 1")).toBeInTheDocument();
    expect(within(list).getByText("Borrador")).toBeInTheDocument();
    expect(within(list).getByText("7.251,65 UF")).toBeInTheDocument();
    expect(within(list).getByText("$ 297.317.650")).toBeInTheDocument();
  });

  it("the summary shows overhead, profit, VAT, retention and total in UF and pesos", () => {
    sessionState.permissions = { budget: ["read"] };

    render(<PaymentsView />);

    const totals = screen.getByRole("region", { name: "Totales" });
    expect(within(totals).getByText("Gastos generales (13 %)")).toBeInTheDocument();
    expect(within(totals).getByText("-318,06")).toBeInTheDocument();
    expect(within(totals).getByText("-$ 13.040.460")).toBeInTheDocument();
    expect(within(totals).getAllByText("7.251,65").length).toBeGreaterThan(0);
    expect(within(totals).getByText("$ 297.317.650")).toBeInTheDocument();
  });

  it("the preparer can send, recalculate and edit the declared progress of a draft, but not approve", () => {
    sessionState.permissions = { budget: ["read", "write"] };

    render(<PaymentsView />);

    expect(screen.getByRole("button", { name: /Enviar al mandante/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Recalcular/ })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Aprobar/ })).not.toBeInTheDocument();
    expect(screen.getByLabelText("Avance declarado de 1.2 Empalmes provisorios")).toHaveValue("100");
    // Ya hay uno abierto: el siguiente se prepara cuando se apruebe.
    expect(screen.queryByRole("button", { name: /Preparar estado de pago/ })).not.toBeInTheDocument();
  });

  it("the owner approves or observes a submitted statement and cannot edit it", () => {
    sessionState.permissions = { budget: ["read", "approve"] };
    show(statement({ status: "enviado", submittedBy: "Dani", submittedAt: "2027-12-15T13:00:00Z" }));

    render(<PaymentsView />);

    expect(screen.getByRole("button", { name: /Aprobar/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Observar/ })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Enviar al mandante/ })).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/Avance declarado de/)).not.toBeInTheDocument();
  });

  it("offers to prepare the next one when every statement is approved", () => {
    sessionState.permissions = { budget: ["read", "write"] };
    show(statement({ status: "aprobado" }));

    render(<PaymentsView />);

    expect(screen.getByRole("button", { name: /Preparar estado de pago/ })).toBeInTheDocument();
  });

  it("filters the lines by floor and by chapter", () => {
    sessionState.permissions = { budget: ["read"] };

    render(<PaymentsView />);
    fireEvent.change(screen.getByLabelText("Piso"), { target: { value: "2" } });

    expect(screen.getByText("Empalmes provisorios")).toBeInTheDocument();
    expect(screen.queryByText("Instalación de faenas")).not.toBeInTheDocument();
    expect(screen.getByText("1 de 2 partidas")).toBeInTheDocument();
  });
});
