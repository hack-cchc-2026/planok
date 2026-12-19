import { normalizeTenantSlug, validateLoginForm } from "./validate-login-form";

const VALID = { tenantSlug: "demo", email: "auditor@demo.probee.cl", password: "clave" };

describe("validateLoginForm", () => {
  it("accepts valid values", () => {
    expect(validateLoginForm(VALID)).toEqual({});
  });

  it("asks for every empty field", () => {
    const errors = validateLoginForm({ tenantSlug: " ", email: "", password: "" });

    expect(Object.keys(errors)).toEqual(["tenantSlug", "email", "password"]);
  });

  it("rejects slugs with spaces or symbols", () => {
    expect(validateLoginForm({ ...VALID, tenantSlug: "mi obra" }).tenantSlug).toBeDefined();
    expect(validateLoginForm({ ...VALID, tenantSlug: "-demo" }).tenantSlug).toBeDefined();
  });

  it("rejects malformed emails", () => {
    expect(validateLoginForm({ ...VALID, email: "auditor" }).email).toBe("Revisa el formato del correo.");
  });
});

describe("normalizeTenantSlug", () => {
  it("trims and lowercases", () => {
    expect(normalizeTenantSlug("  Demo ")).toBe("demo");
  });
});
