import type { WorkItem, Zone } from "@/types";

import type { NavItem } from "./nav-types";
import type { Command } from "./search-commands";

export function buildCommands(
  navigationItems: readonly NavItem[],
  workItems: WorkItem[],
  zones: Zone[],
): Command[] {
  const zoneNames = new Map(zones.map((zone) => [zone.id, zone.name]));

  const pageCommands: Command[] = navigationItems
    .filter((item) => item.isAvailable)
    .map((item) => ({
      id: `page-${item.href}`,
      group: "Páginas",
      label: item.label,
      hint: `Ir a ${item.label.toLowerCase()}`,
      href: item.href,
    }));

  const workItemCommands: Command[] = workItems.map((workItem) => ({
    id: workItem.id,
    group: "Partidas",
    label: workItem.name,
    hint: (workItem.zoneId && zoneNames.get(workItem.zoneId)) || "Plano",
    href: `/plan?workItem=${workItem.id}`,
  }));

  return [...pageCommands, ...workItemCommands];
}
