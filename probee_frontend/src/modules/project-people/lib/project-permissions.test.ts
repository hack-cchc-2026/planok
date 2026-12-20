import { describe, expect, it } from "vitest";

import { describePermissions, hasAnyPermission, toggleProjectPermission } from "./project-permissions";

describe("toggleProjectPermission", () => {
  it("adds read when writing and removes the module when read is removed", () => {
    const withWrite = toggleProjectPermission({}, "evidence", "write");

    expect(withWrite).toEqual({ evidence: ["read", "write"] });
    expect(toggleProjectPermission(withWrite, "evidence", "read")).toEqual({});
  });
});

describe("describePermissions", () => {
  it("lists modules in catalog order", () => {
    expect(describePermissions({ budget: ["read"], evidence: ["read", "write"] })).toBe(
      "Auditar: ver, registrar · Presupuesto y pagos: ver",
    );
    expect(hasAnyPermission({ plan: [] })).toBe(false);
  });
});
