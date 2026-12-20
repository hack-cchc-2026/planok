import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import type { ProjectSummary } from "@/types";

import { UserMenuProjects } from "./UserMenuProjects";

const PROJECTS: ProjectSummary[] = [
  { id: "p1", name: "Auditorio", status: "activo", cutoffDate: null },
  { id: "p2", name: "Teatro Norte", status: "borrador", cutoffDate: null },
];

describe("UserMenuProjects", () => {
  it("shows the selected project in a select and chooses another one, closing the menu", () => {
    const onSelect = vi.fn();
    const onDone = vi.fn();
    render(<UserMenuProjects projects={PROJECTS} selectedProjectId="p1" onSelect={onSelect} onDone={onDone} />);

    const select = screen.getByLabelText("Proyecto");

    expect(select).toHaveValue("p1");
    expect(screen.getByRole("option", { name: "Teatro Norte (Borrador)" })).toBeTruthy();

    fireEvent.change(select, { target: { value: "p2" } });

    expect(onDone).toHaveBeenCalledTimes(1);
    expect(onSelect).toHaveBeenCalledWith("p2");
  });

  it("offers a new project only when it can create one", () => {
    const { rerender } = render(
      <UserMenuProjects projects={PROJECTS} selectedProjectId="p1" onSelect={vi.fn()} onDone={vi.fn()} />,
    );

    expect(screen.queryByRole("menuitem", { name: "Nuevo proyecto" })).toBeNull();

    rerender(
      <UserMenuProjects projects={PROJECTS} selectedProjectId="p1" onSelect={vi.fn()} onCreate={vi.fn()} onDone={vi.fn()} />,
    );

    expect(screen.getByRole("menuitem", { name: "Nuevo proyecto" })).toBeTruthy();
  });
});
