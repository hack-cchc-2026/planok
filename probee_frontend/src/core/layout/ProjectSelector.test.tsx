import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import type { ProjectSummary } from "@/types";

import { ProjectSelector } from "./ProjectSelector";

const PROJECTS: ProjectSummary[] = [
  { id: "auditorium", name: "Auditorio", status: "activo", cutoffDate: "2026-12-18" },
  { id: "north", name: "Teatro Norte", status: "borrador", cutoffDate: null },
  { id: "old", name: "Bodega", status: "archivado", cutoffDate: null },
];

function openSelector(onCreate?: () => void, onChange = vi.fn()) {
  render(<ProjectSelector projects={PROJECTS} selectedProjectId="auditorium" onChange={onChange} onCreate={onCreate} />);
  fireEvent.click(screen.getByRole("button", { name: "Proyecto: Auditorio" }));

  return { onChange };
}

describe("ProjectSelector", () => {
  it("lists every project of the organization with its status", () => {
    openSelector();

    const options = within(screen.getByRole("listbox", { name: "Proyectos" })).getAllByRole("option");
    expect(options.map((option) => option.textContent)).toEqual(["AuditorioActivo", "Teatro NorteBorrador", "BodegaArchivado"]);
    expect(options[0]?.getAttribute("aria-selected")).toBe("true");
  });

  it("chooses another project", () => {
    const { onChange } = openSelector();

    fireEvent.click(screen.getByRole("button", { name: /Teatro Norte/ }));

    expect(onChange).toHaveBeenCalledWith("north");
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  it("offers a new project at the end to someone who can write the plan", () => {
    const onCreate = vi.fn();
    openSelector(onCreate);

    fireEvent.click(screen.getByRole("button", { name: "Nuevo proyecto" }));

    expect(onCreate).toHaveBeenCalled();
  });

  it("hides the new project button without plan:write", () => {
    openSelector(undefined);

    expect(screen.queryByRole("button", { name: "Nuevo proyecto" })).toBeNull();
  });
});
