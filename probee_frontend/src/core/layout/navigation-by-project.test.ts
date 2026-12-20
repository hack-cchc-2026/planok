import { describe, expect, it } from "vitest";

import { userInProject } from "@/shared/lib/permissions";
import type { SessionUser } from "@/types";

import { buildNavigationItems } from "./build-navigation-items";

// Persona de la constructora: sin permisos de organización, con presupuesto solo en el auditorio.
const carlos: SessionUser = {
  id: "u-carlos",
  name: "Carlos Constructora",
  email: "constructora@demo.probee.cl",
  company: "Constructora demo",
  tenant: { id: "t1", slug: "demo", name: "Demo" },
  enabledModules: ["plan", "evidence", "review", "dashboard", "budget"],
  permissions: {},
  projectPermissions: {
    auditorium: { plan: ["read"], evidence: ["read", "write"], dashboard: ["read"], budget: ["read", "write"] },
    mirador: { dashboard: ["read"] },
  },
};

function menuIn(projectId: string | null): string[] {
  return buildNavigationItems(userInProject(carlos, projectId).permissions).map((item) => item.label);
}

describe("menu by selected project", () => {
  it("shows what the person can do in the selected project", () => {
    expect(menuIn("auditorium")).toEqual(["Plano", "Proyectos", "Criterios", "Panel", "Auditar", "Estados de pago", "Actividad"]);
    expect(menuIn("mirador")).toEqual(["Panel", "Actividad"]);
  });

  it("shows nothing before a project is chosen when there are no organization permissions", () => {
    expect(menuIn(null)).toEqual([]);
  });
});
