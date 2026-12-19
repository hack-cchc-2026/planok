import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import type { WorkItem } from "@/types";

import { WorkItemTable } from "./WorkItemTable";

function workItem(id: string, overrides: Partial<WorkItem> = {}): WorkItem {
  return {
    id,
    zoneId: null,
    name: `Actividad ${id}`,
    weightBp: 2500,
    plannedDate: "2027-06-04",
    criteria: [],
    edtCode: id,
    chapter: "OBRA GRUESA",
    level: null,
    kind: "pago",
    declaredPct: 97,
    ...overrides,
  };
}

const WORK_ITEMS = [
  workItem("2.3", { chapter: "MOVIMIENTO DE TIERRAS" }),
  workItem("3.3", { level: -2 }),
  workItem("3.11", { level: 1, declaredPct: null }),
  workItem("9.4", { chapter: null, kind: "control", weightBp: 0 }),
];

describe("WorkItemTable", () => {
  it("lists work items with floor, weight in percent, declared progress and status", () => {
    render(<WorkItemTable workItems={WORK_ITEMS} statuses={{ "2.3": "cumplida" }} statusNotes={{}} onOpen={vi.fn()} />);

    expect(screen.getByText("4 de 4 partidas. Este proyecto aún no tiene plano dibujado.")).toBeTruthy();
    expect(screen.getByRole("cell", { name: "Subterráneo 2" })).toBeTruthy();
    expect(screen.getAllByText("25,00 %")).toHaveLength(3);
    expect(screen.getByText("Control")).toBeTruthy();
    expect(screen.getAllByText("97 %")).toHaveLength(3);
    expect(screen.getByText("Cumplida")).toBeTruthy();
  });

  it("filters by floor and by chapter", () => {
    render(<WorkItemTable workItems={WORK_ITEMS} statuses={{}} statusNotes={{}} onOpen={vi.fn()} />);

    fireEvent.change(screen.getByLabelText("Piso"), { target: { value: "global" } });
    expect(screen.getByText("2 de 4 partidas. Este proyecto aún no tiene plano dibujado.")).toBeTruthy();

    fireEvent.change(screen.getByLabelText("Piso"), { target: { value: "todos" } });
    fireEvent.change(screen.getByLabelText("Capítulo"), { target: { value: "OBRA GRUESA" } });
    expect(screen.queryByText("Actividad 2.3")).toBeNull();
    expect(screen.getByText("Actividad 3.11")).toBeTruthy();
  });

  it("opens a work item", () => {
    const onOpen = vi.fn();
    render(<WorkItemTable workItems={WORK_ITEMS} statuses={{}} statusNotes={{}} onOpen={onOpen} />);

    fireEvent.click(screen.getByRole("button", { name: "Actividad 3.3" }));

    expect(onOpen).toHaveBeenCalledWith("3.3");
  });
});
