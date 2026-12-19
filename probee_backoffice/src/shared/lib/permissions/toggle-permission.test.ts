import { countPermissions, limitToEnabledModules, togglePermission } from "./toggle-permission";

describe("togglePermission", () => {
  it("adds read when granting write or approve", () => {
    expect(togglePermission({}, "review", "approve")).toEqual({ review: ["read", "approve"] });
  });

  it("removes only the action when it is not read", () => {
    expect(togglePermission({ plan: ["read", "write"] }, "plan", "write")).toEqual({ plan: ["read"] });
  });

  it("removes the whole module when read is turned off", () => {
    expect(togglePermission({ plan: ["read", "write"] }, "plan", "read")).toEqual({});
  });

  it("does not mutate the input", () => {
    const permissions = { plan: ["read" as const] };
    togglePermission(permissions, "plan", "write");
    expect(permissions).toEqual({ plan: ["read"] });
  });
});

describe("limitToEnabledModules", () => {
  it("drops disabled modules", () => {
    expect(limitToEnabledModules({ plan: ["read"], mcp: ["read"] }, ["plan"])).toEqual({ plan: ["read"] });
  });
});

describe("countPermissions", () => {
  it("counts every action", () => {
    expect(countPermissions({ plan: ["read", "write"], dashboard: ["read"] })).toBe(3);
  });
});
