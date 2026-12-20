import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import type { PlanSheet, WorkItem } from "@/types";

import { SheetFormModal } from "./SheetFormModal";
import { SheetPlanView } from "./SheetPlanView";

const createSheet = vi.fn();
const replaceSheetZones = vi.fn();
const deleteSheet = vi.fn();
const generateCriteriaProposals = vi.fn();

vi.mock("@/shared/lib/data-source", () => ({
  useDataSource: () => ({ createSheet, replaceSheetZones, deleteSheet, generateCriteriaProposals }),
}));

beforeAll(() => {
  // jsdom no trae matchMedia; la modal la usa para el modo móvil.
  vi.stubGlobal("matchMedia", (query: string) => ({
    matches: false,
    media: query,
    addEventListener: () => {},
    removeEventListener: () => {},
  }));
});

const SHEET: PlanSheet = {
  id: "L-1",
  name: "Planta tipo",
  code: "ARQ-01",
  levels: [2, 3],
  imageUrl: "/api/files/demo/F-1",
  width: 2400,
  height: 1300,
  sourceFileId: "F-0",
  sourcePage: null,
  layers: [{ id: "C-1", name: "Eléctrica", discipline: "electrica", imageUrl: "/api/files/demo/F-2", width: 2400, height: 1300 }],
  zones: [
    { id: "R-1", name: "DEPTO X01", floorPlan: { left: 10, top: 10, width: 20, height: 30 }, sheetId: "L-1" },
    { id: "R-2", name: "DEPTO X02", floorPlan: { left: 40, top: 10, width: 20, height: 30 }, sheetId: "L-1" },
  ],
  proposedZones: [],
};

function workItem(id: string, zoneId: string, level: number): WorkItem {
  return { id, zoneId, level, name: `Tabiques ${id}`, weightBp: 100, plannedDate: "2027-01-01", criteria: [] };
}

const WORK_ITEMS = [workItem("P1", "R-1", 2), workItem("P2", "R-2", 3), workItem("P3", "R-2", 2)];

function renderView(overrides: Partial<Parameters<typeof SheetPlanView>[0]> = {}) {
  const onOpenWorkItem = vi.fn();
  const onSelectZone = vi.fn();

  render(
    <SheetPlanView
      sheets={[SHEET]}
      workItems={WORK_ITEMS}
      statuses={{ P1: "atrasada", P3: "cumplida" }}
      statusNotes={{}}
      visibleWorkItemIds={null}
      selectedZoneId={null}
      canEdit
      onSelectZone={onSelectZone}
      onOpenWorkItem={onOpenWorkItem}
      {...overrides}
    />,
  );

  return { onOpenWorkItem, onSelectZone };
}

describe("SheetPlanView", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("shows the work items and zone statuses of the chosen floor", () => {
    const { onOpenWorkItem } = renderView();

    expect(screen.getByRole("button", { name: /DEPTO X01: Con atraso/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /DEPTO X02: Con avance/ })).toBeInTheDocument();
    expect(screen.getByText("Tabiques P1")).toBeInTheDocument();
    expect(screen.queryByText("Tabiques P2")).not.toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Piso"), { target: { value: "3" } });

    expect(screen.getByText("Tabiques P2")).toBeInTheDocument();
    expect(screen.queryByText("Tabiques P1")).not.toBeInTheDocument();

    fireEvent.click(screen.getByText("Tabiques P2"));
    expect(onOpenWorkItem).toHaveBeenCalledWith("P2");
  });

  it("proposes criteria from the specialty layers of the sheet and says how", async () => {
    generateCriteriaProposals.mockResolvedValue({
      created: 24,
      byRules: 24,
      byModel: 0,
      repeated: 0,
      usedModel: false,
      warnings: ["El asistente no está configurado en la organización: se propusieron criterios solo con reglas."],
      proposals: [],
    });
    renderView();

    fireEvent.click(screen.getByRole("button", { name: "Proponer criterios" }));

    const dialog = await screen.findByRole("dialog");
    expect(generateCriteriaProposals).toHaveBeenCalledWith({ sheetId: "L-1", useModel: true });
    expect(within(dialog).getByText("Se propusieron 24 criterios: todos con reglas.")).toBeInTheDocument();
    expect(within(dialog).getByText(/solo con reglas/)).toBeInTheDocument();
    expect(within(dialog).getByRole("link", { name: "Revisar criterios" })).toHaveAttribute("href", "/criteria");
  });

  it("without layers or without plan write there is nothing to propose", () => {
    renderView({ sheets: [{ ...SHEET, layers: [] }] });
    expect(screen.queryByRole("button", { name: "Proponer criterios" })).not.toBeInTheDocument();
  });

  it("selects a zone and turns specialty layers on", () => {
    const { onSelectZone } = renderView({ selectedZoneId: "R-1" });

    expect(screen.getByText("En DEPTO X01")).toBeInTheDocument();
    expect(screen.queryByText("Tabiques P3")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /DEPTO X01:/ }));
    expect(onSelectZone).toHaveBeenCalledWith(null);

    expect(screen.queryByAltText("Capa Eléctrica")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Eléctrica" }));
    expect(screen.getByAltText("Capa Eléctrica")).toBeInTheDocument();
  });

  it("hides the editing actions from readers", () => {
    renderView({ canEdit: false });

    expect(screen.queryByRole("button", { name: /Editar recintos/ })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Agregar lámina/ })).not.toBeInTheDocument();
  });

  it("adds the proposed zones and saves them with the existing ones", async () => {
    replaceSheetZones.mockResolvedValue(SHEET);
    renderView({
      sheets: [{ ...SHEET, zones: [SHEET.zones[0]!], proposedZones: [{ name: "PASILLO", floorPlan: { left: 0, top: 50, width: 100, height: 10 } }] }],
    });

    fireEvent.click(screen.getByRole("button", { name: /Editar recintos/ }));
    fireEvent.click(screen.getByRole("button", { name: "Usar recintos propuestos (1)" }));
    fireEvent.click(screen.getByRole("button", { name: "Guardar recintos" }));

    await waitFor(() => expect(replaceSheetZones).toHaveBeenCalledTimes(1));
    expect(replaceSheetZones).toHaveBeenCalledWith("L-1", [
      { id: "R-1", name: "DEPTO X01", floorPlan: SHEET.zones[0]!.floorPlan },
      { name: "PASILLO", floorPlan: { left: 0, top: 50, width: 100, height: 10 } },
    ]);
    await waitFor(() => expect(screen.queryByRole("button", { name: "Guardar recintos" })).not.toBeInTheDocument());
  });

  it("shows why a zone cannot be removed", async () => {
    replaceSheetZones.mockRejectedValue(new Error("El recinto «DEPTO X02» tiene partidas: muévelas antes de quitarlo"));
    renderView();

    fireEvent.click(screen.getByRole("button", { name: /Editar recintos/ }));
    fireEvent.click(screen.getByRole("button", { name: "Quitar DEPTO X02" }));
    fireEvent.click(screen.getByRole("button", { name: "Guardar recintos" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("tiene partidas");
  });
});

describe("SheetFormModal", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("uploads a sheet with the floors it covers", async () => {
    createSheet.mockResolvedValue({ ...SHEET, id: "L-9" });
    const onSaved = vi.fn();
    render(<SheetFormModal mode={{ kind: "sheet" }} onClose={vi.fn()} onSaved={onSaved} />);
    const dialog = screen.getByRole("dialog");
    const file = new File(["0"], "ARQ-01_Planta_Tipo.dxf", { type: "application/dxf" });

    fireEvent.change(within(dialog).getByLabelText(/Archivo/), { target: { files: [file] } });

    expect(within(dialog).getByLabelText("Código")).toHaveValue("ARQ-01");
    fireEvent.change(within(dialog).getByLabelText("Pisos que cubre"), { target: { value: "2-14" } });

    expect(within(dialog).getByText("Pisos 2 al 14")).toBeInTheDocument();
    expect(within(dialog).queryByLabelText("Página del PDF")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Subir" }));

    await waitFor(() => expect(onSaved).toHaveBeenCalledWith("L-9", expect.objectContaining({ id: "L-9" })));
    expect(createSheet).toHaveBeenCalledWith({
      file,
      name: "Planta Tipo",
      code: "ARQ-01",
      levels: Array.from({ length: 13 }, (_value, index) => index + 2),
      page: null,
    });
  });

  it("asks for the page of a PDF and explains unreadable floors", async () => {
    render(<SheetFormModal mode={{ kind: "sheet" }} onClose={vi.fn()} onSaved={vi.fn()} />);
    const dialog = screen.getByRole("dialog");

    fireEvent.change(within(dialog).getByLabelText(/Archivo/), {
      target: { files: [new File(["%PDF"], "planos.pdf", { type: "application/pdf" })] },
    });
    fireEvent.change(within(dialog).getByLabelText("Pisos que cubre"), { target: { value: "dos" } });
    fireEvent.click(screen.getByRole("button", { name: "Subir" }));

    expect(within(dialog).getByLabelText("Página del PDF")).toBeInTheDocument();
    expect(await within(dialog).findByRole("alert")).toHaveTextContent("No se entiende «dos»");
    expect(createSheet).not.toHaveBeenCalled();
  });
});
