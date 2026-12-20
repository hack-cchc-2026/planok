import { Map } from "lucide-react";
import { describe, expect, it } from "vitest";

import type { NavItem } from "./nav-types";
import { splitBottomNavItems } from "./split-bottom-nav-items";

function buildItem(href: string): NavItem {
  return { label: href, href, icon: Map, isAvailable: true };
}

describe("splitBottomNavItems", () => {
  it("moves dashboard, report, payments, MCP agents and activity to the user menu keeping order", () => {
    const split = splitBottomNavItems([
      buildItem("/plan"),
      buildItem("/dashboard"),
      buildItem("/report"),
      buildItem("/payments"),
      buildItem("/connections"),
      buildItem("/assistant"),
      buildItem("/activity"),
    ]);

    expect(split.barItems.map((item) => item.href)).toEqual(["/plan", "/assistant"]);
    expect(split.menuItems.map((item) => item.href)).toEqual(["/dashboard", "/report", "/payments", "/connections", "/activity"]);
  });
});
