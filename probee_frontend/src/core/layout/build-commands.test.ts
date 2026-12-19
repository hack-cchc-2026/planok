import { Map } from "lucide-react";

import { buildCommands } from "./build-commands";
import type { NavItem } from "./nav-types";

const NAVIGATION: NavItem[] = [
  { label: "Plano", href: "/plan", icon: Map, isAvailable: true },
  { label: "Auditar", href: "/audit", icon: Map, isAvailable: false },
];

describe("buildCommands", () => {
  it("lists only available pages and every work item", () => {
    const commands = buildCommands(
      NAVIGATION,
      [{ id: "P04", zoneId: "z-stalls", name: "Luminarias", weightBp: 700, plannedDate: "2026-12-16", criteria: [] }],
      [{ id: "z-stalls", name: "Platea", floorPlan: { left: 0, top: 0, width: 1, height: 1 } }],
    );

    expect(commands.map((command) => command.href)).toEqual(["/plan", "/plan?workItem=P04"]);
    expect(commands[1]).toMatchObject({ group: "Partidas", hint: "Platea" });
  });
});
