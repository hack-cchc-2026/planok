import type { SessionUser } from "@/types";

import { mergePermissions, permissionsInAnyProject, userInProject } from "./user-in-project";

const user: SessionUser = {
  id: "u1",
  name: "Ernesto",
  email: "ernesto@andes.cl",
  company: "Constructora Andes",
  tenant: { id: "t1", slug: "demo", name: "Demo" },
  enabledModules: ["plan", "budget", "report"],
  permissions: { report: ["read"] },
  projectPermissions: { mirador: { plan: ["write", "read"], budget: ["read"] } },
};

describe("userInProject", () => {
  it("adds the chosen project's permissions to the organization ones", () => {
    expect(userInProject(user, "mirador").permissions).toEqual({ report: ["read"], plan: ["read", "write"], budget: ["read"] });
  });

  it("keeps the organization permissions in other projects or without a project", () => {
    expect(userInProject(user, "bodega")).toBe(user);
    expect(userInProject(user, null)).toBe(user);
  });

  it("merges actions without repeating them", () => {
    expect(mergePermissions({ plan: ["read"] }, { plan: ["approve", "read"] }, undefined)).toEqual({ plan: ["read", "approve"] });
  });
});

describe("permissionsInAnyProject", () => {
  it("adds every project's permissions to the organization ones", () => {
    expect(permissionsInAnyProject({ ...user, permissions: {} })).toEqual({ plan: ["read", "write"], budget: ["read"] });
  });
});
