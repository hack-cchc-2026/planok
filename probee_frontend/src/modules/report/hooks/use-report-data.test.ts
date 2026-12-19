import { renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useReportData } from "./use-report-data";

const getReport = vi.fn();
const dataSource = { getReport };

vi.mock("@/shared/lib/data-source", () => ({
  useDataSource: () => dataSource,
}));

describe("useReportData", () => {
  beforeEach(() => {
    getReport.mockReset();
  });

  it("loads the report once from the data source", async () => {
    getReport.mockResolvedValue({ projectName: "Auditorio" });

    const { result } = renderHook(() => useReportData());

    await waitFor(() => expect(result.current.data).toEqual({ projectName: "Auditorio" }));
    expect(getReport).toHaveBeenCalledTimes(1);
  });

  it("exposes the error message when the load fails", async () => {
    getReport.mockRejectedValue(new Error("Sin conexión"));

    const { result } = renderHook(() => useReportData());

    await waitFor(() => expect(result.current.error).toBe("Sin conexión"));
  });
});
