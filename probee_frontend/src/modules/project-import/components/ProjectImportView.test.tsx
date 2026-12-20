import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ProjectSelectionProvider, type ProjectSelectionContextValue } from "@/shared/lib/project-selection";
import type { ImportProposal, ImportWorkItem, ProjectCard } from "@/types";

import { ProjectImportView } from "./ProjectImportView";

const push = vi.fn();
const uploadProjectDocuments = vi.fn();
const getImportProposal = vi.fn();
const applyImport = vi.fn();
const arrangePlanAfterImport = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push }),
  useSearchParams: () => new URLSearchParams("project=mirador"),
}));
vi.mock("@/shared/lib/data-source", () => ({
  useDataSource: () => ({ uploadProjectDocuments, getImportProposal, applyImport, arrangePlanAfterImport }),
}));

const MIRADOR: ProjectCard = {
  id: "mirador",
  name: "Edificio Mirador Los Aromos",
  status: "borrador",
  cutoffDate: null,
  today: "2026-12-19",
  workItemCount: 0,
  actualProgress: 0,
  plannedProgress: 0,
};

function workItem(id: string, overrides: Partial<ImportWorkItem> = {}): ImportWorkItem {
  return {
    id,
    name: `Actividad ${id}`,
    edtCode: id,
    chapter: "OBRA GRUESA",
    level: null,
    plannedStart: "2027-03-01",
    plannedDate: "2027-03-19",
    weightBp: 5000,
    kind: "pago",
    declaredPct: 100,
    plannedPct: 100,
    source: "Gantt",
    ...overrides,
  };
}

const PROPOSAL: ImportProposal = {
  project: {
    name: null,
    address: "Av. Irarrázaval 4100, Ñuñoa",
    startDate: "2027-03-01",
    endDate: "2028-09-26",
    cutoffDate: "2027-12-15",
    ownerName: "Inmobiliaria Aromos SpA",
    contractorName: "Constructora Cordillera Ltda.",
    contractMode: "Suma alzada",
    retentionPct: 5,
    currency: "UF",
    ufValue: 41000,
    vatPct: 19,
    overheadPct: 13,
    profitPct: 7,
    contractAmount: null,
  },
  sources: { cutoffDate: "02_Carta_Gantt.xlsx · hoja Programa" },
  budget: {
    sheetName: "Presupuesto",
    directCost: 194886.81,
    itemCount: 63,
    chapters: [{ code: "3", name: "OBRA GRUESA", directCost: 47393.8, paymentItemCount: 2, source: "Presupuesto" }],
  },
  workItems: [
    workItem("3.11", { level: 1 }),
    workItem("3.12", { level: 2 }),
    workItem("9.4", { chapter: null, kind: "control", weightBp: 0 }),
  ],
  warnings: [{ origin: "gantt", message: "El capítulo 9 de la Gantt no está en el presupuesto." }],
  documents: [],
  weightSumBp: 10_000,
  paymentItemCount: 2,
  controlItemCount: 1,
};

function renderView(overrides: Partial<ProjectSelectionContextValue> = {}) {
  const value: ProjectSelectionContextValue = {
    projects: [MIRADOR],
    selectedProject: null,
    hasLoaded: true,
    isLoading: false,
    error: null,
    reload: vi.fn(),
    selectProject: vi.fn(),
    createProject: vi.fn(),
    updateProject: vi.fn().mockResolvedValue({ ...MIRADOR, status: "activo" }),
    canCreateProject: true,
    canChangeProjectStatus: true,
    canSeeAmounts: true,
    openCreateProject: vi.fn(),
    ...overrides,
  };
  render(
    <ProjectSelectionProvider value={value}>
      <ProjectImportView />
    </ProjectSelectionProvider>,
  );

  return value;
}

async function goToWorkItems() {
  fireEvent.click(screen.getByRole("button", { name: "Continuar con los ya cargados" }));
  await screen.findByRole("heading", { name: "2. Revisa el proyecto y el contrato" });
  fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
}

describe("ProjectImportView", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    getImportProposal.mockResolvedValue(PROPOSAL);
    uploadProjectDocuments.mockResolvedValue([]);
    applyImport.mockResolvedValue({ ...MIRADOR });
    arrangePlanAfterImport.mockResolvedValue({
      sheetId: "L-1",
      zones: 7,
      layers: 1,
      workItems: 3,
      assigned: 2,
      assignedByModel: 1,
      unassigned: 1,
      workItemsWithNewCriteria: 2,
      usedModel: true,
      warnings: [],
    });
  });

  it("uploads the chosen files with their type and then reads the proposal", async () => {
    renderView();
    const budget = new File(["x"], "01_Presupuesto.xlsx");

    fireEvent.change(screen.getByLabelText("Presupuesto"), { target: { files: [budget] } });
    fireEvent.click(screen.getByRole("button", { name: "Subir y leer documentos" }));

    await screen.findByRole("heading", { name: "2. Revisa el proyecto y el contrato" });
    expect(uploadProjectDocuments).toHaveBeenCalledWith("mirador", [{ file: budget, docType: "presupuesto" }]);
    expect(getImportProposal).toHaveBeenCalledWith("mirador");
  });

  it("shows project data with its source, the project name when the sheet has none, and budget amounts", async () => {
    renderView();

    fireEvent.click(screen.getByRole("button", { name: "Continuar con los ya cargados" }));

    expect(await screen.findByLabelText("Nombre")).toHaveProperty("value", "Edificio Mirador Los Aromos");
    expect(screen.getByLabelText("Fecha de corte")).toHaveProperty("value", "2027-12-15");
    expect(screen.getByText("Origen: 02_Carta_Gantt.xlsx · hoja Programa")).toBeTruthy();
    expect(screen.getByText("194.886,81")).toBeTruthy();
    expect(screen.getByLabelText("Valor UF ($)")).toHaveProperty("value", "41000");
  });

  it("without budget read does not show the contract amount or the UF value", async () => {
    renderView({ canSeeAmounts: false });

    fireEvent.click(screen.getByRole("button", { name: "Continuar con los ya cargados" }));

    expect(await screen.findByLabelText("IVA (%)")).toHaveProperty("value", "19");
    expect(screen.queryByLabelText("Valor UF ($)")).toBeNull();
    expect(screen.queryByLabelText("Monto del contrato")).toBeNull();
  });

  it("shows work items with weights in percent and no amounts", async () => {
    renderView();
    await goToWorkItems();

    expect(screen.getByLabelText("Peso de Actividad 3.11")).toHaveProperty("value", "50");
    expect(screen.queryByText("194.886,81")).toBeNull();
    expect(screen.getByText("100,00 %")).toBeTruthy();
  });

  it("filters work items by floor", async () => {
    renderView();
    await goToWorkItems();

    fireEvent.change(screen.getByLabelText("Piso"), { target: { value: "2" } });

    expect(screen.queryByLabelText("Nombre de 3.11")).toBeNull();
    expect(screen.getByLabelText("Nombre de 3.12")).toBeTruthy();
  });

  it("does not save while weights do not sum 100 %", async () => {
    renderView();
    await goToWorkItems();

    fireEvent.change(screen.getByLabelText("Peso de Actividad 3.11"), { target: { value: "40" } });
    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));

    const problems = screen.getByRole("list", { name: "Problemas que impiden guardar" });
    expect(within(problems).getByText(/suman 90,00 %/)).toBeTruthy();
    expect(screen.getByRole("button", { name: /Guardar en el borrador/ })).toHaveProperty("disabled", true);
  });

  it("saves the reviewed proposal and activates the project", async () => {
    const selection = renderView();
    await goToWorkItems();

    fireEvent.change(screen.getByLabelText("Nombre de 3.12"), { target: { value: "Obra gruesa piso 2" } });
    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
    expect(screen.getByText("El capítulo 9 de la Gantt no está en el presupuesto.")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: /Guardar en el borrador/ }));

    await screen.findByText("Se guardaron 3 partidas en el borrador.");
    const request = applyImport.mock.calls[0]?.[1];
    expect(request?.project.name).toBe("Edificio Mirador Los Aromos");
    expect(request?.workItems[1].name).toBe("Obra gruesa piso 2");

    fireEvent.click(screen.getByRole("button", { name: "Activar proyecto" }));
    await waitFor(() => expect(push).toHaveBeenCalledWith("/dashboard"));
    expect(selection.updateProject).toHaveBeenCalledWith("mirador", { status: "activo" });
  });

  it("offers the plan as a document and arranges the work items in it after saving", async () => {
    renderView();
    const plan = new File(["x"], "A-101.dxf");

    fireEvent.change(screen.getByLabelText("Plano"), { target: { files: [plan] } });
    fireEvent.click(screen.getByRole("button", { name: "Subir y leer documentos" }));
    await screen.findByRole("heading", { name: "2. Revisa el proyecto y el contrato" });
    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
    fireEvent.click(screen.getByRole("button", { name: /Guardar en el borrador/ }));

    await screen.findByText(/2 partidas quedaron en su recinto del plano y 1 quedó sin recinto/);
    expect(uploadProjectDocuments).toHaveBeenCalledWith("mirador", [{ file: plan, docType: "plano" }]);
    expect(arrangePlanAfterImport).toHaveBeenCalledWith("mirador");
    expect(screen.getByText(/criterios de calidad para 2 partidas/)).toBeTruthy();
    expect(screen.getByText(/1 especialidad quedó como capa/)).toBeTruthy();
    expect(screen.getByRole("button", { name: "Activar proyecto" })).toBeTruthy();
  });

  it("uploads one document per specialty file with the specialty type", async () => {
    renderView();
    const electrical = new File(["x"], "ELE-01.dxf");
    const plumbing = new File(["x"], "SAN-01.dxf");

    fireEvent.change(screen.getByLabelText("Especialidades"), { target: { files: [electrical, plumbing] } });
    fireEvent.click(screen.getByRole("button", { name: "Subir y leer documentos" }));

    await screen.findByRole("heading", { name: "2. Revisa el proyecto y el contrato" });
    expect(uploadProjectDocuments).toHaveBeenCalledWith("mirador", [
      { file: electrical, docType: "especialidad" },
      { file: plumbing, docType: "especialidad" },
    ]);
  });

  it("keeps the saved work items and warns when arranging them in the plan fails", async () => {
    arrangePlanAfterImport.mockRejectedValue(new Error("No se pudo leer el plano."));
    renderView();
    await goToWorkItems();
    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
    fireEvent.click(screen.getByRole("button", { name: /Guardar en el borrador/ }));

    await screen.findByText("Se guardaron 3 partidas en el borrador.");
    expect(screen.getByText(/pero no se pudo leer el plano\. Puedes hacerlo a mano/)).toBeTruthy();
    expect(screen.getByRole("button", { name: "Activar proyecto" })).toBeTruthy();
  });

  it("does not offer activation without plan:approve", async () => {
    renderView({ canChangeProjectStatus: false });
    await goToWorkItems();
    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
    fireEvent.click(screen.getByRole("button", { name: /Guardar en el borrador/ }));

    await screen.findByText(/Quien aprueba el plan/);
    expect(screen.queryByRole("button", { name: "Activar proyecto" })).toBeNull();
  });

  it("does not load documents into an active project", () => {
    renderView({ projects: [{ ...MIRADOR, status: "activo" }] });

    expect(screen.getByText("No se pueden cargar documentos")).toBeTruthy();
  });

  it("warns that a budget or Gantt in PDF is read by the assistant, and not for Excel", () => {
    renderView();

    fireEvent.change(screen.getByLabelText("Carta Gantt"), { target: { files: [new File(["x"], "02_Carta_Gantt.xlsx")] } });
    expect(screen.queryByRole("note")).toBeNull();

    fireEvent.change(screen.getByLabelText("Presupuesto"), { target: { files: [new File(["%PDF"], "01_Presupuesto.pdf", { type: "application/pdf" })] } });
    expect(screen.getByRole("note")).toHaveTextContent("Se leerá con el asistente; revisa los datos antes de aplicar.");
    expect(screen.getByLabelText("Presupuesto").getAttribute("accept")).toContain(".pdf");
  });

  it("marks what the assistant read from a PDF with its page and points to the warnings", async () => {
    getImportProposal.mockResolvedValue({
      ...PROPOSAL,
      sources: { cutoffDate: "02_Carta_Gantt.pdf · página 1 · modelo" },
      modelFields: ["cutoffDate"],
      budget: {
        ...PROPOSAL.budget!,
        readByModel: true,
        chapters: [{ ...PROPOSAL.budget!.chapters[0], readByModel: true, page: 2, source: "01_Presupuesto.pdf · página 2 · modelo" }],
      },
      workItems: PROPOSAL.workItems.map((item) => ({ ...item, readByModel: true, page: 3, source: "02_Carta_Gantt.pdf · página 3 · modelo" })),
    });
    renderView();

    fireEvent.click(screen.getByRole("button", { name: "Continuar con los ya cargados" }));
    await screen.findByRole("heading", { name: "2. Revisa el proyecto y el contrato" });

    expect(screen.getByRole("status")).toHaveTextContent("El asistente transcribió el presupuesto o la Gantt desde un PDF");
    expect(screen.getByRole("status")).toHaveTextContent("Hay 1 advertencia en el paso 4.");
    expect(screen.getByText("Asistente · pág. 1").closest("span")?.getAttribute("title")).toBe(
      "Leído por el asistente: 02_Carta_Gantt.pdf · página 1 · modelo. Revísalo antes de aplicar.",
    );
    expect(screen.getByText("Asistente · pág. 2")).toBeTruthy();
    expect(screen.getByText(/PDF transcrito por el asistente: 63 líneas/)).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: /Siguiente/ }));
    expect(screen.getAllByText("Asistente · pág. 3")).toHaveLength(3);
  });
});
