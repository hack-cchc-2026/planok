import { describe, expect, it } from "vitest";

import type { ActivityEntry } from "@/types";

import { filterActivity } from "./filter-activity";
import { groupActivityByDay } from "./group-activity-by-day";
import { summarizeActivity } from "./summarize-activity";

function buildEntry(overrides: Partial<ActivityEntry>): ActivityEntry {
  return {
    id: 1,
    userId: "u1",
    userName: "Daniela Auditora",
    userEmail: "auditor@demo.probee.cl",
    channel: "web",
    action: "create_evidence",
    module: "evidence",
    summary: "Registró evidencia de Señalética",
    status: "success",
    details: {},
    createdAt: "2026-12-19T15:00:00Z",
    ...overrides,
  };
}

const NOW = new Date("2026-12-19T20:00:00Z");

describe("filterActivity", () => {
  const entries = [
    buildEntry({ id: 1 }),
    buildEntry({ id: 2, summary: "Revisó una evidencia", status: "denied", userName: "Rodrigo Revisor" }),
  ];

  it("filters by status", () => {
    expect(filterActivity(entries, "", "denied").map((entry) => entry.id)).toEqual([2]);
  });

  it("searches summary and person ignoring accents and case", () => {
    expect(filterActivity(entries, "SENALETICA", "").map((entry) => entry.id)).toEqual([1]);
    expect(filterActivity(entries, "rodrigo", "").map((entry) => entry.id)).toEqual([2]);
  });
});

describe("groupActivityByDay", () => {
  it("labels today, yesterday and older days in Santiago time", () => {
    const groups = groupActivityByDay([
      buildEntry({ id: 1, createdAt: "2026-12-19T15:00:00Z" }),
      buildEntry({ id: 2, createdAt: "2026-12-19T12:00:00Z" }),
      buildEntry({ id: 3, createdAt: "2026-12-18T15:00:00Z" }),
      buildEntry({ id: 4, createdAt: "2026-12-15T15:00:00Z" }),
    ], NOW);

    expect(groups.map((group) => [group.label, group.entries.length])).toEqual([
      ["Hoy", 2],
      ["Ayer", 1],
      ["Martes, 15 de diciembre", 1],
    ]);
  });

  it("uses the Santiago day boundary, not UTC", () => {
    const groups = groupActivityByDay([buildEntry({ createdAt: "2026-12-20T01:00:00Z" })], NOW);

    expect(groups[0]?.label).toBe("Hoy");
  });
});

describe("summarizeActivity", () => {
  it("counts entries, people, issues and channels", () => {
    const summary = summarizeActivity([
      buildEntry({ id: 1 }),
      buildEntry({ id: 2, channel: "assistant", status: "error" }),
      buildEntry({ id: 3, channel: "mcp", userId: "u2" }),
    ]);

    expect(summary).toEqual({
      total: 3,
      people: 2,
      issues: 1,
      byChannel: { web: 1, assistant: 1, mcp: 1 },
    });
  });
});
