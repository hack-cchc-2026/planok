import { describe, expect, it } from "vitest";

import {
  ALL_FILTER,
  filterByFloorAndChapter,
  formatLevel,
  GLOBAL_LEVEL_FILTER,
  listChapters,
  listLevels,
} from "./floor-chapter-filters";

const ITEMS = [
  { id: "1.1", level: null, chapter: "OBRAS PROVISORIAS" },
  { id: "3.3", level: -2, chapter: "OBRA GRUESA" },
  { id: "3.11", level: 1, chapter: "OBRA GRUESA" },
  { id: "3.12", level: 2, chapter: "OBRA GRUESA" },
  { id: "9.4", level: undefined, chapter: null },
];

describe("floor and chapter filters", () => {
  it("names floors, basements and global work items", () => {
    expect(formatLevel(5)).toBe("Piso 5");
    expect(formatLevel(-2)).toBe("Subterráneo 2");
    expect(formatLevel(null)).toBe("Todo el proyecto");
  });

  it("lists floors in order and chapters as they come", () => {
    expect(listLevels(ITEMS)).toEqual([-2, 1, 2]);
    expect(listChapters(ITEMS)).toEqual(["OBRAS PROVISORIAS", "OBRA GRUESA"]);
  });

  it("filters by floor and chapter", () => {
    expect(filterByFloorAndChapter(ITEMS, { level: "-2", chapter: ALL_FILTER }).map(({ id }) => id)).toEqual(["3.3"]);
    expect(filterByFloorAndChapter(ITEMS, { level: GLOBAL_LEVEL_FILTER, chapter: ALL_FILTER }).map(({ id }) => id)).toEqual(["1.1", "9.4"]);
    expect(filterByFloorAndChapter(ITEMS, { level: ALL_FILTER, chapter: "OBRA GRUESA" })).toHaveLength(3);
  });
});
