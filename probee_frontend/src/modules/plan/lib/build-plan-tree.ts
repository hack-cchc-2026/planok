import type { ProjectStatus, ProjectSummary, WorkItem, WorkItemStatus, Zone } from "@/types";

import { calculateZoneTone } from "./calculate-zone-tone";
import { ZONE_TONE_COLORS } from "./zone-tone";

export type PlanTreeNodeKind = "project" | "plan" | "zone";

export const MAIN_PLAN_NODE_ID = "plan-main";
/** Nodo del proyecto elegido: el único que muestra sus planos y recintos. */
export const SELECTED_PROJECT_NODE_ID = "project";

export interface PlanTreeNode {
  id: string;
  kind: PlanTreeNodeKind;
  label: string;
  badge: string;
  badgeColor: string;
  /** Sin conteo en los proyectos que no están elegidos (sus datos no se cargan). */
  count: number | null;
  zoneId: string | null;
  /** Solo en los nodos de proyecto. */
  projectId?: string;
  /** Línea pequeña bajo el nombre; en los proyectos, "Proyecto · Activo". */
  subtitle?: string;
  children: PlanTreeNode[];
}

const PROJECT_BADGE_COLOR = "#6366f1";
const PLAN_BADGE_COLOR = "#0ea5e9";
const OTHER_PROJECT_BADGE_COLOR = "#94a3b8";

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
    id: SELECTED_PROJECT_NODE_ID,
    kind: "project",
    label: projectName,
    badge: firstLetter(projectName),
    badgeColor: PROJECT_BADGE_COLOR,
    count: 1,
    zoneId: null,
    children: [planNode],
  };
}

const PROJECT_STATUS_NAMES: Record<ProjectStatus, string> = {
  borrador: "Borrador",
  activo: "Activo",
  archivado: "Archivado",
};

export function buildProjectSubtitle(status: ProjectStatus): string {
  return `Proyecto · ${PROJECT_STATUS_NAMES[status]}`;
}

/**
 * Un nodo por proyecto de la organización, en el orden en que llegan. El elegido lleva su árbol
 * (planta general y recintos); los demás solo se nombran y al tocarlos se eligen.
 */
export function buildProjectForest(
  projects: readonly ProjectSummary[],
  selectedProjectId: string | null,
  selectedTree: PlanTreeNode | null,
): PlanTreeNode[] {
  return projects.map((project) => {
    const label = project.name;
    const subtitle = buildProjectSubtitle(project.status);

    if (project.id === selectedProjectId) {
      return {
        ...(selectedTree ?? {
          id: SELECTED_PROJECT_NODE_ID,
          kind: "project" as const,
          badgeColor: PROJECT_BADGE_COLOR,
          count: 0,
          zoneId: null,
          children: [],
        }),
        label,
        subtitle,
        badge: firstLetter(project.name),
        projectId: project.id,
      };
    }

    return {
      id: `project:${project.id}`,
      kind: "project",
      label,
      subtitle,
      badge: firstLetter(project.name),
      badgeColor: OTHER_PROJECT_BADGE_COLOR,
      count: null,
      zoneId: null,
      projectId: project.id,
      children: [],
    };
  });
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
