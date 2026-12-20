import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import type { ProjectSummary } from "@/types";

import { UserMenuProjects } from "./UserMenuProjects";

const PROJECTS: ProjectSummary[] = [
  { id: "p1", name: "Auditorio", status: "activo", cutoffDate: null },
  { id: "p2", name: "Teatro Norte", status: "borrador", cutoffDate: null },
];

describe("UserMenuProjects", () => {
  it("marks the selected project and chooses another one, closing the menu", () => {
    const onSelect = vi.fn();
    const onDone = vi.fn();
    render(<UserMenuProjects projects={PROJECTS} selectedProjectId="p1" onSelect={onSelect} onDone={onDone} />);

    expect(screen.getByRole("menuitemradio", { name: /Auditorio/ })).toHaveAttribute("aria-checked", "true");

    fireEvent.click(screen.getByRole("menuitemradio", { name: /Teatro Norte/ }));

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
