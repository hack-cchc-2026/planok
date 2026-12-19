import { hasPermission } from "./has-permission";

describe("hasPermission", () => {
  it("returns true when the module has the action", () => {
    expect(hasPermission({ review: ["read", "approve"] }, "review", "approve")).toBe(true);
  });

  it("defaults to read", () => {
    expect(hasPermission({ plan: ["read"] }, "plan")).toBe(true);
  });

  it("returns false for missing modules or actions", () => {
    expect(hasPermission({ plan: ["read"] }, "plan", "write")).toBe(false);
    expect(hasPermission({}, "dashboard")).toBe(false);
    expect(hasPermission(undefined, "dashboard")).toBe(false);
  });
});
