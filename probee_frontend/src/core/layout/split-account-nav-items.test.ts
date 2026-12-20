import { Map } from "lucide-react";
import { describe, expect, it } from "vitest";

import type { NavItem } from "./nav-types";
import { splitAccountNavItems } from "./split-account-nav-items";

function buildItem(href: string): NavItem {
  return { label: href, href, icon: Map, isAvailable: true };
}

describe("splitAccountNavItems", () => {
  it("keeps MCP agents and activity out of the main menu on every screen size", () => {
    const split = splitAccountNavItems([
      buildItem("/plan"),
      buildItem("/connections"),
      buildItem("/dashboard"),
      buildItem("/activity"),
    ]);

    expect(split.primaryItems.map((item) => item.href)).toEqual(["/plan", "/dashboard"]);
    expect(split.accountItems.map((item) => item.href)).toEqual(["/connections", "/activity"]);
  });
});
