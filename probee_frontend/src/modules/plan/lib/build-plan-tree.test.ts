import type { ProjectSummary, WorkItem, Zone } from "@/types";

import {
  buildPlanTree,
  buildProjectForest,
  filterPlanTree,
  MAIN_PLAN_NODE_ID,
  SELECTED_PROJECT_NODE_ID,
} from "./build-plan-tree";

const ZONES: Zone[] = [
  { id: "z-stage", name: "Escenario", floorPlan: { left: 0, top: 0, width: 1, height: 1 } },
  { id: "z-stalls", name: "Platea", floorPlan: { left: 0, top: 0, width: 1, height: 1 } },
];

const WORK_ITEMS: WorkItem[] = [
  { id: "P04", zoneId: "z-stalls", name: "Luminarias", weightBp: 700, plannedDate: "2026-12-16", criteria: [] },
  { id: "P05", zoneId: "z-stalls", name: "Alfombra", weightBp: 900, plannedDate: "2026-12-14", criteria: [] },
];

describe("buildPlanTree", () => {
  const tree = buildPlanTree("Auditorio", ZONES, WORK_ITEMS, { P04: "atrasada", P05: "cumplida" });

  it("nests project, main plan and zones", () => {
    expect(tree.kind).toBe("project");
    expect(tree.children[0]).toMatchObject({ id: MAIN_PLAN_NODE_ID, kind: "plan", count: 2 });
    expect(tree.children[0]?.children.map((zone) => zone.label)).toEqual(["Escenario", "Platea"]);
  });

  it("counts work items per zone and colors the badge by tone", () => {
    const stalls = tree.children[0]?.children[1];

    expect(stalls).toMatchObject({ count: 2, badge: "P", badgeColor: "#dc2626" });
  });

  it("uses a gray badge for zones without progress", () => {
    expect(tree.children[0]?.children[0]?.badgeColor).toBe("#64748b");
  });
});

describe("filterPlanTree", () => {
  const tree = buildPlanTree("Auditorio", ZONES, WORK_ITEMS, {});

  it("returns the same tree for an empty query", () => {
    expect(filterPlanTree(tree, "  ")).toBe(tree);
  });

  it("keeps ancestors of a matching zone", () => {
    const filtered = filterPlanTree(tree, "plate");

    expect(filtered?.children[0]?.children.map((zone) => zone.label)).toEqual(["Platea"]);
  });

  it("returns null when nothing matches", () => {
    expect(filterPlanTree(tree, "zzz")).toBeNull();
  });
});

describe("buildProjectForest", () => {
  const projects: ProjectSummary[] = [
    { id: "auditorium", name: "Auditorio", status: "activo", cutoffDate: "2026-12-18" },
    { id: "north", name: "Teatro Norte", status: "borrador", cutoffDate: null },
  ];
  const tree = buildPlanTree("Auditorio", ZONES, WORK_ITEMS, {});

  it("gives one node per project and only the selected one carries its plans", () => {
    const forest = buildProjectForest(projects, "auditorium", tree);

    expect(forest.map((node) => [node.id, node.projectId, node.children.length])).toEqual([
      [SELECTED_PROJECT_NODE_ID, "auditorium", 1],
      ["project:north", "north", 0],
    ]);
    expect(forest[1]?.count).toBeNull();
  });

  it("names each project and tells its status under the name", () => {
    const forest = buildProjectForest(projects, "north", null);

    expect(forest.map((node) => [node.label, node.subtitle])).toEqual([
      ["Auditorio", "Proyecto · Activo"],
      ["Teatro Norte", "Proyecto · Borrador"],
    ]);
    expect(forest[1]).toMatchObject({ id: SELECTED_PROJECT_NODE_ID, count: 0, children: [] });
  });
});
