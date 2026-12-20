import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import { ProjectSelectionProvider, type ProjectSelectionContextValue } from "@/shared/lib/project-selection";
import type { ProjectCard } from "@/types";

import { EMPTY_PROJECT_MESSAGE } from "./ProjectCard";
import { ProjectsView } from "./ProjectsView";

const push = vi.fn();

const sessionState: { permissions: Record<string, string[]> } = { permissions: {} };

vi.mock("next/navigation", () => ({ useRouter: () => ({ push }) }));
vi.mock("@/shared/lib/session", () => ({ useSession: () => ({ user: { permissions: sessionState.permissions } }) }));

const AUDITORIUM: ProjectCard = {
  id: "auditorium",
  name: "Auditorio",
  status: "activo",
  cutoffDate: "2026-12-18",
  today: "2026-12-18",
  workItemCount: 15,
  actualProgress: 27,
  plannedProgress: 59,
};
const NORTH: ProjectCard = {
  id: "north",
  name: "Teatro Norte",
  status: "borrador",
  cutoffDate: null,
  address: "Av. Matta 123",
  today: "2026-12-19",
  workItemCount: 0,
  actualProgress: 0,
  plannedProgress: 0,
};

function renderView(overrides: Partial<ProjectSelectionContextValue> = {}) {
  const value: ProjectSelectionContextValue = {
    projects: [AUDITORIUM, NORTH],
    selectedProject: AUDITORIUM,
    hasLoaded: true,
    isLoading: false,
    error: null,
    reload: vi.fn(),
    selectProject: vi.fn(),
    createProject: vi.fn(),
    updateProject: vi.fn().mockResolvedValue(NORTH),
    canCreateProject: true,
    canChangeProjectStatus: true,
    openCreateProject: vi.fn(),
    ...overrides,
  };
  render(
    <ProjectSelectionProvider value={value}>
      <ProjectsView />
    </ProjectSelectionProvider>,
  );

  return value;
}

describe("ProjectsView", () => {
  beforeAll(() => {
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  beforeEach(() => {
    push.mockReset();
    sessionState.permissions = {};
  });

  it("opens the people of a project only with users:read", () => {
    renderView();
    expect(screen.queryByRole("button", { name: "Personas de Auditorio" })).toBeNull();
  });

  it("goes to the people of a project from its card", () => {
    sessionState.permissions = { users: ["read"] };
    renderView();

    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Teatro Norte" }));
    fireEvent.click(screen.getByRole("menuitem", { name: "Personas de Teatro Norte" }));

    expect(push).toHaveBeenCalledWith("/projects/people?project=north");
  });

  it("shows a card per project with status, progress, work items and cutoff date", () => {
    renderView();

    const card = screen.getByRole("group", { name: "Auditorio" });
    expect(within(card).getByText("Activo")).toBeTruthy();
    expect(within(card).getByText("27%")).toBeTruthy();
    expect(within(card).getByText("59%")).toBeTruthy();
    expect(within(card).getByText("15")).toBeTruthy();
    expect(within(card).getByText("18 dic 2026")).toBeTruthy();
  });

  it("explains that a project without work items has no plans yet", () => {
    renderView();

    const card = screen.getByRole("group", { name: "Teatro Norte" });
    expect(within(card).getByText(EMPTY_PROJECT_MESSAGE)).toBeTruthy();
    expect(within(card).queryByRole("progressbar")).toBeNull();
  });

  it("opens a project: chooses it and goes to the plan", () => {
    const value = renderView();

    fireEvent.click(screen.getByRole("button", { name: "Abrir Teatro Norte" }));

    expect(value.selectProject).toHaveBeenCalledWith("north");
    expect(push).toHaveBeenCalledWith("/plan");
  });

  it("loads documents only into drafts, from their card", () => {
    renderView();

    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Auditorio" }));
    expect(screen.queryByRole("menuitem", { name: "Cargar documentos de Auditorio" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Auditorio" }));
    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Teatro Norte" }));
    fireEvent.click(screen.getByRole("menuitem", { name: "Cargar documentos de Teatro Norte" }));

    expect(push).toHaveBeenCalledWith("/projects/import?project=north");
  });

  it("activates a draft with plan:approve", async () => {
    const value = renderView();

    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Teatro Norte" }));
    fireEvent.click(screen.getByRole("menuitem", { name: "Activar Teatro Norte" }));

    await waitFor(() => expect(value.updateProject).toHaveBeenCalledWith("north", { status: "activo" }));
    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Auditorio" }));
    expect(screen.queryByRole("menuitem", { name: "Activar Auditorio" })).toBeNull();
  });

  it("archives after confirming", async () => {
    const value = renderView();
    vi.spyOn(window, "confirm").mockReturnValue(true);

    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Auditorio" }));
    fireEvent.click(screen.getByRole("menuitem", { name: "Archivar Auditorio" }));

    await waitFor(() => expect(value.updateProject).toHaveBeenCalledWith("auditorium", { status: "archivado" }));
  });

  it("edits the name and data with plan:write, sending only what changed", async () => {
    const value = renderView();

    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Teatro Norte" }));
    fireEvent.click(screen.getByRole("menuitem", { name: "Editar Teatro Norte" }));
    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "Teatro Sur" } });
    fireEvent.click(screen.getByRole("button", { name: "Guardar cambios" }));

    await waitFor(() => expect(value.updateProject).toHaveBeenCalledWith("north", { name: "Teatro Sur" }));
  });

  it("without permissions only lets you open projects", () => {
    renderView({ canCreateProject: false, canChangeProjectStatus: false });

    expect(screen.queryByRole("button", { name: "Nuevo proyecto" })).toBeNull();
    expect(screen.queryByRole("button", { name: /^Más acciones/ })).toBeNull();
    expect(screen.queryByRole("button", { name: /^Activar/ })).toBeNull();
    expect(screen.queryByRole("button", { name: /^Archivar/ })).toBeNull();
    expect(screen.queryByRole("button", { name: /^Cargar documentos/ })).toBeNull();
    expect(screen.getAllByRole("button", { name: /^Abrir/ })).toHaveLength(2);
  });

  it("with plan:write but not plan:approve it edits but does not activate or archive", () => {
    renderView({ canChangeProjectStatus: false });

    expect(screen.getByRole("button", { name: "Nuevo proyecto" })).toBeTruthy();
    expect(screen.getAllByRole("button", { name: /^Más acciones/ })).toHaveLength(2);
    fireEvent.click(screen.getByRole("button", { name: "Más acciones de Teatro Norte" }));
    expect(screen.getByRole("menuitem", { name: "Cargar documentos de Teatro Norte" })).toBeTruthy();
    expect(screen.queryByRole("menuitem", { name: /^Activar/ })).toBeNull();
    expect(screen.queryByRole("menuitem", { name: /^Archivar/ })).toBeNull();
  });
});
