import { describe, expect, it } from "vitest";

import type { ProjectCard } from "@/types";

import { filterProjects } from "./filter-projects";

function buildProject(overrides: Partial<ProjectCard>): ProjectCard {
  return {
    id: "p1",
    name: "Auditorio",
    status: "activo",
    cutoffDate: null,
    address: "Las Condes",
    today: "2026-12-18",
    workItemCount: 15,
    actualProgress: 27,
    plannedProgress: 59,
    ...overrides,
  } as ProjectCard;
}

const PROJECTS = [
  buildProject({ id: "p1", name: "Auditorio" }),
  buildProject({ id: "p2", name: "Teatro Norte", status: "borrador", workItemCount: 0, actualProgress: 0, address: "Ñuñoa" }),
  buildProject({ id: "p3", name: "Bodega", status: "archivado", workItemCount: 40, actualProgress: 90 }),
];

function ids(projects: ProjectCard[]): string[] {
  return projects.map((project) => project.id);
}

describe("filterProjects", () => {
  it("filters by status", () => {
    expect(ids(filterProjects(PROJECTS, "", "borrador", "name-asc"))).toEqual(["p2"]);
  });

  it("searches name and address ignoring accents", () => {
    expect(ids(filterProjects(PROJECTS, "nunoa", "all", "name-asc"))).toEqual(["p2"]);
  });

  it("sorts by name, progress and work items", () => {
    expect(ids(filterProjects(PROJECTS, "", "all", "name-asc"))).toEqual(["p1", "p3", "p2"]);
    expect(ids(filterProjects(PROJECTS, "", "all", "name-desc"))).toEqual(["p2", "p3", "p1"]);
    expect(ids(filterProjects(PROJECTS, "", "all", "progress-desc"))).toEqual(["p3", "p1", "p2"]);
    expect(ids(filterProjects(PROJECTS, "", "all", "work-items-desc"))).toEqual(["p3", "p1", "p2"]);
  });
});
