import { afterEach, describe, expect, it, vi } from "vitest";
import { DATA_CHANGED_EVENT } from "./data-change-event";
import { HttpDataSource } from "./http-data-source";
import { MemoryDataSource } from "./memory-data-source";
import { MEMORY_REVIEW_EVIDENCE_MESSAGE } from "./memory-messages";

const REVIEWER = { role: "revisor", name: "Revisor Uno" } as const;

describe("HttpDataSource.reviewEvidence", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("sends a PATCH with the role headers and a JSON body", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ id: "E5", status: "verificada" }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const dataSource = new HttpDataSource(() => REVIEWER);
    const evidence = await dataSource.reviewEvidence({ evidenceId: "E5", status: "verificada" });

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    const headers = init.headers as Record<string, string>;

    expect(path).toBe("/api/evidences/E5");
    expect(init.method).toBe("PATCH");
    expect(headers["X-Role"]).toBe("revisor");
    expect(headers["X-Name"]).toBe("Revisor Uno");
    expect(headers["Content-Type"]).toBe("application/json");
    expect(JSON.parse(init.body as string)).toEqual({ status: "verificada" });
    expect(evidence.status).toBe("verificada");
  });

  it("sends the rejection reason", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response("{}", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    await new HttpDataSource(() => REVIEWER).reviewEvidence({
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
    const dataSource = new HttpDataSource(() => REVIEWER);

    await expect(
      dataSource.reviewEvidence({ evidenceId: "E5", status: "rechazada" }),
    ).rejects.toThrow("Motivo obligatorio");
    expect(listener).not.toHaveBeenCalled();

    await dataSource.reviewEvidence({ evidenceId: "E5", status: "verificada" });

    expect(listener).toHaveBeenCalledTimes(1);

    window.removeEventListener(DATA_CHANGED_EVENT, listener);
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

  it("reads the report with the role headers and does not notify changes", async () => {
    const listener = vi.fn();
    window.addEventListener(DATA_CHANGED_EVENT, listener);
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ projectName: "Auditorio" }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const report = await new HttpDataSource(() => REVIEWER).getReport();

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    const headers = init.headers as Record<string, string>;
    expect(path).toBe("/api/report");
    expect(init.method ?? "GET").toBe("GET");
    expect(headers["X-Role"]).toBe("revisor");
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
