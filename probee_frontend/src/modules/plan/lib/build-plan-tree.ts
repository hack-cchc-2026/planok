import type { WorkItem, WorkItemStatus, Zone } from "@/types";

import { calculateZoneTone } from "./calculate-zone-tone";
import { ZONE_TONE_COLORS } from "./zone-tone";

export type PlanTreeNodeKind = "project" | "plan" | "zone";

export const MAIN_PLAN_NODE_ID = "plan-main";

export interface PlanTreeNode {
  id: string;
  kind: PlanTreeNodeKind;
  label: string;
  badge: string;
  badgeColor: string;
  count: number;
  zoneId: string | null;
  children: PlanTreeNode[];
}

const PROJECT_BADGE_COLOR = "#6366f1";
const PLAN_BADGE_COLOR = "#0ea5e9";

function firstLetter(text: string): string {
  return text.trim().charAt(0).toUpperCase();
}

export function buildPlanTree(
  projectName: string,
  zones: Zone[],
  workItems: WorkItem[],
  statuses: Record<string, WorkItemStatus>,
): PlanTreeNode {
  const zoneNodes: PlanTreeNode[] = zones.map((zone) => {
    const zoneItems = workItems.filter((workItem) => workItem.zoneId === zone.id);
    const tone = calculateZoneTone(zoneItems.map((workItem) => statuses[workItem.id] ?? "pendiente"));

    return {
      id: zone.id,
      kind: "zone",
      label: zone.name,
      badge: firstLetter(zone.name),
      badgeColor: ZONE_TONE_COLORS[tone],
      count: zoneItems.length,
      zoneId: zone.id,
      children: [],
    };
  });

  const planNode: PlanTreeNode = {
    id: MAIN_PLAN_NODE_ID,
    kind: "plan",
    label: "Planta general",
    badge: "P",
    badgeColor: PLAN_BADGE_COLOR,
    count: zoneNodes.length,
    zoneId: null,
    children: zoneNodes,
  };

  return {
    id: "project",
    kind: "project",
    label: projectName,
    badge: firstLetter(projectName),
    badgeColor: PROJECT_BADGE_COLOR,
    count: 1,
    zoneId: null,
    children: [planNode],
  };
}

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function filterPlanTree(node: PlanTreeNode, query: string): PlanTreeNode | null {
  const normalizedQuery = normalize(query.trim());

  if (!normalizedQuery)
    return node;

  if (normalize(node.label).includes(normalizedQuery))
    return node;

  const matchingChildren = node.children
    .map((child) => filterPlanTree(child, query))
    .filter((child): child is PlanTreeNode => child !== null);

  if (matchingChildren.length === 0)
    return null;

  return { ...node, children: matchingChildren };
}
