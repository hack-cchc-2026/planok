import { buildNavigationItems, resolveHomePath } from "./build-navigation-items";

describe("buildNavigationItems", () => {
  it("shows only the modules the user can use", () => {
    const items = buildNavigationItems({ dashboard: ["read"], report: ["read"] });

    expect(items.map((item) => item.label)).toEqual(["Panel", "Informe"]);
  });

  it("requires write on evidence to show Auditar", () => {
    expect(buildNavigationItems({ evidence: ["read"] })).toEqual([]);
    expect(buildNavigationItems({ evidence: ["read", "write"] }).map((item) => item.label)).toEqual(["Auditar"]);
  });
});

describe("resolveHomePath", () => {
  it("returns the first available page", () => {
    expect(resolveHomePath({ plan: ["read"], dashboard: ["read"] })).toBe("/plan");
    expect(resolveHomePath({ dashboard: ["read"] })).toBe("/dashboard");
  });

  it("returns null when no page is available", () => {
    expect(resolveHomePath({ review: ["read"] })).toBeNull();
    expect(resolveHomePath({})).toBeNull();
  });
});
