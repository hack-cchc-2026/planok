import { Map } from "lucide-react";

import type { NavItem } from "./nav-types";
import { resolveActiveNav } from "./resolve-active-nav";

const ITEMS: NavItem[] = [
  { label: "Plano", href: "/plan", icon: Map, isAvailable: true },
  { label: "Auditar", href: "/audit", icon: Map, isAvailable: false },
];

describe("resolveActiveNav", () => {
  it("returns the index of the item matching the pathname", () => {
    expect(resolveActiveNav(ITEMS, "/plan")).toBe(0);
  });

  it("matches nested paths", () => {
    expect(resolveActiveNav(ITEMS, "/plan/zone")).toBe(0);
  });

  it("never marks an unavailable item as active", () => {
    expect(resolveActiveNav(ITEMS, "/audit")).toBe(-1);
  });

  it("returns -1 when nothing matches", () => {
    expect(resolveActiveNav(ITEMS, "/other")).toBe(-1);
  });
});
