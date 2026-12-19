import { describe, expect, it } from "vitest";

import type { ProjectSummary } from "@/types";

import { resolveSelectedProjectId } from "./resolve-selected-project-id";

function project(id: string, status: ProjectSummary["status"]): ProjectSummary {
  return { id, name: id, status, cutoffDate: null };
}

describe("resolveSelectedProjectId", () => {
  const projects = [project("draft", "borrador"), project("auditorium", "activo"), project("tower", "activo")];

  it("keeps the project stored in the session when it still exists", () => {
    expect(resolveSelectedProjectId(projects, "tower")).toBe("tower");
    expect(resolveSelectedProjectId(projects, "draft")).toBe("draft");
  });

  it("falls back to the first active project", () => {
    expect(resolveSelectedProjectId(projects, null)).toBe("auditorium");
    expect(resolveSelectedProjectId(projects, "deleted")).toBe("auditorium");
  });

  it("uses the first project when none is active", () => {
    expect(resolveSelectedProjectId([project("old", "archivado"), project("draft", "borrador")], null)).toBe("old");
  });

  it("is null when the tenant has no projects", () => {
    expect(resolveSelectedProjectId([], "auditorium")).toBeNull();
  });
});
