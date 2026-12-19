import { Map } from "lucide-react";

import { buildBreadcrumb } from "./build-breadcrumb";
import type { NavItem } from "./nav-types";

const ITEMS: NavItem[] = [{ label: "Plano", href: "/plan", icon: Map, isAvailable: true }];

describe("buildBreadcrumb", () => {
  it("puts the project first and the active section last", () => {
    expect(buildBreadcrumb(ITEMS, 0, "Auditorio")).toEqual([
      { label: "Auditorio" },
      { label: "Plano", current: true },
    ]);
  });

  it("omits the project while it is loading", () => {
    expect(buildBreadcrumb(ITEMS, 0, null)).toEqual([{ label: "Plano", current: true }]);
  });

  it("falls back to the product name without an active item", () => {
    expect(buildBreadcrumb(ITEMS, -1, null)).toEqual([{ label: "Probee", current: true }]);
  });
});
