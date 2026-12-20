import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import type { OrganizationUser, ProjectMember } from "@/types";

import { ProjectPeopleView } from "./ProjectPeopleView";

const sessionState: { permissions: Record<string, string[]> } = { permissions: {} };
const ADMIN: ProjectMember = {
  userId: "u-admin",
  name: "Ana Admin",
  email: "admin@demo.probee.cl",
  company: "Probee demo",
  isActive: true,
  organizationPermissions: { plan: ["read", "write"], dashboard: ["read"] },
  projectPermissions: {},
  permissions: { plan: ["read", "write"], dashboard: ["read"] },
  grantedBy: null,
  grantedAt: null,
};
const CARLOS: ProjectMember = {
  userId: "u-carlos",
  name: "Carlos Constructora",
  email: "constructora@demo.probee.cl",
  company: "Constructora demo",
  isActive: true,
  organizationPermissions: {},
  projectPermissions: { evidence: ["read", "write"], budget: ["read", "write"] },
  permissions: { evidence: ["read", "write"], budget: ["read", "write"] },
  grantedBy: "Ana Admin",
  grantedAt: "2026-12-19T10:00:00Z",
};
const INES: OrganizationUser = {
  id: "u-ines",
  name: "Inés Inspectora",
  email: "inspector@demo.probee.cl",
  company: "Inspección técnica demo",
  isActive: true,
  permissions: {},
};
const dataSource = {
  listProjectMembers: vi.fn(),
  listOrganizationUsers: vi.fn(),
  saveProjectMember: vi.fn(),
  removeProjectMember: vi.fn(),
};

vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams("project=auditorium") }));
vi.mock("@/shared/lib/session", () => ({
  useSession: () => ({ user: { permissions: sessionState.permissions, enabledModules: ["plan", "evidence", "review", "dashboard", "report", "budget", "users"] } }),
}));
vi.mock("@/shared/lib/data-source", () => ({ useDataSource: () => dataSource }));
vi.mock("@/shared/lib/project-selection", () => ({
  useProjectSelectionContext: () => ({ projects: [{ id: "auditorium", name: "Auditorio" }] }),
}));

describe("ProjectPeopleView", () => {
  beforeAll(() => {
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  beforeEach(() => {
    vi.clearAllMocks();
    sessionState.permissions = { users: ["read", "write"] };
    dataSource.listProjectMembers.mockResolvedValue([ADMIN, CARLOS]);
    dataSource.listOrganizationUsers.mockResolvedValue([INES, { ...INES, id: "u-carlos", name: "Carlos Constructora" }]);
    dataSource.saveProjectMember.mockResolvedValue(null);
    dataSource.removeProjectMember.mockResolvedValue(undefined);
  });

  it("lists the people of the project with their company and permissions", async () => {
    render(<ProjectPeopleView />);

    const list = await screen.findByRole("list", { name: "Personas del proyecto" });
    const carlos = within(list).getByText("Carlos Constructora").closest("li") as HTMLElement;

    expect(within(carlos).getByText("Constructora demo · constructora@demo.probee.cl")).toBeTruthy();
    expect(within(carlos).getByText("En este proyecto: Auditar: ver, registrar · Presupuesto y pagos: ver, registrar")).toBeTruthy();
    expect(within(list).getByText("Organización: Plano: ver, registrar · Panel: ver")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Quitar a Carlos Constructora del proyecto" })).toBeTruthy();
    // Los permisos de organización no se quitan desde el proyecto.
    expect(screen.queryByRole("button", { name: "Quitar a Ana Admin del proyecto" })).toBeNull();
  });

  it("adds an existing person with the chosen permissions", async () => {
    render(<ProjectPeopleView />);

    const select = await screen.findByLabelText("Agregar una persona de la organización");
    await waitFor(() => expect(within(select).getAllByRole("option")).toHaveLength(2));
    fireEvent.change(select, { target: { value: "u-ines" } });
    fireEvent.click(screen.getByRole("button", { name: "Agregar" }));
    fireEvent.click(await screen.findByLabelText("Revisión: Confirmar o rechazar"));
    fireEvent.click(screen.getByRole("button", { name: "Guardar" }));

    await waitFor(() =>
      expect(dataSource.saveProjectMember).toHaveBeenCalledWith("auditorium", "u-ines", { review: ["read", "approve"] }),
    );
  });

  it("removes a person after confirming", async () => {
    vi.spyOn(window, "confirm").mockReturnValue(true);
    render(<ProjectPeopleView />);

    fireEvent.click(await screen.findByRole("button", { name: "Quitar a Carlos Constructora del proyecto" }));

    await waitFor(() => expect(dataSource.removeProjectMember).toHaveBeenCalledWith("auditorium", "u-carlos"));
  });

  it("only shows the people without users:write", async () => {
    sessionState.permissions = { users: ["read"] };
    render(<ProjectPeopleView />);

    await screen.findByRole("list", { name: "Personas del proyecto" });

    expect(screen.queryByLabelText("Agregar una persona de la organización")).toBeNull();
    expect(screen.queryByRole("button", { name: /Cambiar permisos/ })).toBeNull();
    expect(dataSource.listOrganizationUsers).not.toHaveBeenCalled();
  });

  it("says there is no access without users:read", () => {
    sessionState.permissions = {};
    render(<ProjectPeopleView />);

    expect(screen.getByText("Sin acceso")).toBeTruthy();
    expect(dataSource.listProjectMembers).not.toHaveBeenCalled();
  });
});
