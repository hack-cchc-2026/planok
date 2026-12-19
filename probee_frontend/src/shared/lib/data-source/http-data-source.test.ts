import { afterEach, describe, expect, it, vi } from "vitest";
import { DATA_CHANGED_EVENT } from "./data-change-event";
import { HttpDataSource } from "./http-data-source";
import { MemoryDataSource } from "./memory-data-source";
import { MEMORY_REVIEW_EVIDENCE_MESSAGE } from "./memory-messages";
import { NO_PROJECT_SELECTED_MESSAGE } from "./project-messages";

const TOKEN = "token-revisor";
const PROJECT_ID = "auditorium";
const onUnauthorized = () => {};

describe("HttpDataSource.reviewEvidence", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("sends a PATCH with the bearer token and a JSON body", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ id: "E5", status: "verificada" }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const dataSource = new HttpDataSource(() => TOKEN, onUnauthorized, () => PROJECT_ID);
    const evidence = await dataSource.reviewEvidence({ evidenceId: "E5", status: "verificada" });

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    const headers = init.headers as Record<string, string>;

    expect(path).toBe("/api/projects/auditorium/evidences/E5");
    expect(init.method).toBe("PATCH");
    expect(headers.Authorization).toBe("Bearer token-revisor");
    expect(headers["content-type"]).toBe("application/json");
    expect(JSON.parse(init.body as string)).toEqual({ status: "verificada" });
    expect(evidence.status).toBe("verificada");
  });

  it("sends the rejection reason", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response("{}", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    await new HttpDataSource(() => TOKEN, onUnauthorized, () => PROJECT_ID).reviewEvidence({
      evidenceId: "E5",
      status: "rechazada",
      rejectionReason: "Foto borrosa",
    });

    const [, init] = fetchMock.mock.calls[0] as [string, RequestInit];

    expect(JSON.parse(init.body as string)).toEqual({
      status: "rechazada",
      rejectionReason: "Foto borrosa",
    });
  });

  it("notifies data changes only after a successful review", async () => {
    const listener = vi.fn();
    window.addEventListener(DATA_CHANGED_EVENT, listener);
    vi.stubGlobal(
      "fetch",
      vi.fn()
        .mockResolvedValueOnce(new Response(JSON.stringify({ error: "Motivo obligatorio" }), { status: 400 }))
        .mockResolvedValueOnce(new Response("{}", { status: 200 })),
    );
    const dataSource = new HttpDataSource(() => TOKEN, onUnauthorized, () => PROJECT_ID);

    await expect(
      dataSource.reviewEvidence({ evidenceId: "E5", status: "rechazada" }),
    ).rejects.toThrow("Motivo obligatorio");
    expect(listener).not.toHaveBeenCalled();

    await dataSource.reviewEvidence({ evidenceId: "E5", status: "verificada" });

    expect(listener).toHaveBeenCalledTimes(1);

    window.removeEventListener(DATA_CHANGED_EVENT, listener);
  });
});

describe("HttpDataSource projects", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("lists the projects of the organization without a selected project", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify([{ id: "auditorium", name: "Auditorio", status: "activo", cutoffDate: null }]), {
        status: 200,
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const projects = await new HttpDataSource(() => TOKEN, onUnauthorized, () => null).listProjects();

    const [path] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(path).toBe("/api/projects");
    expect(projects.map((project) => project.id)).toEqual(["auditorium"]);
  });

  it("reads the overview of the selected project", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response("{}", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    await new HttpDataSource(() => TOKEN, onUnauthorized, () => "teatro norte").getProjectOverview();

    const [path] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(path).toBe("/api/projects/teatro%20norte");
  });

  it("creates a project in draft with its address and dates", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ id: "n1", name: "Teatro", status: "borrador", cutoffDate: null }), { status: 201 }),
    );
    vi.stubGlobal("fetch", fetchMock);
    const draft = { name: "Teatro", address: "Av. Matta 123", startDate: "2027-01-05", endDate: null };

    const project = await new HttpDataSource(() => TOKEN, onUnauthorized, () => null).createProject(draft);

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect([path, init.method]).toEqual(["/api/projects", "POST"]);
    expect(JSON.parse(init.body as string)).toEqual(draft);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(project.status).toBe("borrador");
  });

  it("updates a project with only the changed fields", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ id: "n1", name: "Teatro", status: "archivado", cutoffDate: null }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await new HttpDataSource(() => TOKEN, onUnauthorized, () => null).updateProject("n 1", { status: "archivado" });

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect([path, init.method]).toEqual(["/api/projects/n%201", "PATCH"]);
    expect(JSON.parse(init.body as string)).toEqual({ status: "archivado" });
  });

  it("asks to choose a project before reading project data", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    await expect(
      new HttpDataSource(() => TOKEN, onUnauthorized, () => null).getDashboard(),
    ).rejects.toThrow(NO_PROJECT_SELECTED_MESSAGE);
    expect(fetchMock).not.toHaveBeenCalled();
  });
});

describe("MemoryDataSource.reviewEvidence", () => {
  it("explains that reviewing requires the server", async () => {
    await expect(
      new MemoryDataSource().reviewEvidence(),
    ).rejects.toThrow(MEMORY_REVIEW_EVIDENCE_MESSAGE);
  });
});

describe("HttpDataSource.getReport", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("reads the report with the bearer token and does not notify changes", async () => {
    const listener = vi.fn();
    window.addEventListener(DATA_CHANGED_EVENT, listener);
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ projectName: "Auditorio" }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const report = await new HttpDataSource(() => TOKEN, onUnauthorized, () => PROJECT_ID).getReport();

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    const headers = init.headers as Record<string, string>;
    expect(path).toBe("/api/projects/auditorium/report");
    expect(init.method ?? "GET").toBe("GET");
    expect(headers.Authorization).toBe("Bearer token-revisor");
    expect(report.projectName).toBe("Auditorio");
    expect(listener).not.toHaveBeenCalled();
    window.removeEventListener(DATA_CHANGED_EVENT, listener);
  });
});

describe("MemoryDataSource.getReport", () => {
  it("returns the seed report fixture", async () => {
    const report = await new MemoryDataSource().getReport();

    expect(report.plannedProgress).toBe(59);
    expect(report.actualProgress).toBe(27);
    expect(report.deviationPoints).toBe(-32);
    expect(report.backingEvidences.map((backing) => backing.workItemId)).toEqual(["P05", "P13", "P01"]);
  });
});

describe("HttpDataSource sheets", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("uploads a sheet as a form with its floors and PDF page", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ id: "L-1" }), { status: 201 }));
    vi.stubGlobal("fetch", fetchMock);
    const file = new File(["%PDF"], "planos.pdf", { type: "application/pdf" });

    await new HttpDataSource(() => TOKEN, onUnauthorized, () => PROJECT_ID).createSheet({
      file,
      name: "Planta tipo",
      code: "ARQ-01",
      levels: [2, 3, 4],
      page: 2,
    });

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    const body = init.body as FormData;

    expect(path).toBe("/api/projects/auditorium/sheets");
    expect(init.method).toBe("POST");
    expect([body.get("name"), body.get("code"), body.get("levels"), body.get("page")]).toEqual([
      "Planta tipo",
      "ARQ-01",
      "2,3,4",
      "2",
    ]);
    expect((body.get("file") as File).name).toBe("planos.pdf");
  });

  it("saves the zones of a sheet and places a work item in a zone", async () => {
    const fetchMock = vi.fn().mockImplementation(async () => new Response("{}", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    const dataSource = new HttpDataSource(() => TOKEN, onUnauthorized, () => PROJECT_ID);
    const zone = { name: "DEPTO X01", floorPlan: { left: 1, top: 2, width: 3, height: 4 } };

    await dataSource.replaceSheetZones("L-1", [zone]);
    await dataSource.assignWorkItemZone("P 1", null);

    const [zonesPath, zonesInit] = fetchMock.mock.calls[0] as [string, RequestInit];
    const [assignPath, assignInit] = fetchMock.mock.calls[1] as [string, RequestInit];

    expect([zonesPath, zonesInit.method, JSON.parse(zonesInit.body as string)]).toEqual([
      "/api/projects/auditorium/sheets/L-1/zones",
      "PUT",
      { zones: [zone] },
    ]);
    expect([assignPath, assignInit.method, JSON.parse(assignInit.body as string)]).toEqual([
      "/api/projects/auditorium/work-items/P%201/zone",
      "PATCH",
      { zoneId: null },
    ]);
  });

  it("the sample data has no sheets", async () => {
    await expect(new MemoryDataSource().listSheets()).resolves.toEqual([]);
  });
});
