/** Filtro por piso y capítulo para partidas importadas de una Gantt (sirve para la propuesta y para el plan). */

interface FloorAndChapter {
  level?: number | null;
  chapter?: string | null;
}

export interface FloorChapterFilters {
  /** ALL_FILTER, GLOBAL_LEVEL_FILTER (sin piso) o el número de piso como texto. */
  level: string;
  /** ALL_FILTER o el nombre del capítulo. */
  chapter: string;
}

export const ALL_FILTER = "todos";
export const GLOBAL_LEVEL_FILTER = "global";
export const NO_FLOOR_CHAPTER_FILTERS: FloorChapterFilters = { level: ALL_FILTER, chapter: ALL_FILTER };

export function formatLevel(level: number | null | undefined): string {
  if (level === null || level === undefined)
    return "Todo el proyecto";

  return level < 0 ? `Subterráneo ${Math.abs(level)}` : `Piso ${level}`;
}

export function listLevels(items: FloorAndChapter[]): number[] {
  const levels = new Set<number>();

  for (const item of items) {
    if (item.level !== null && item.level !== undefined)
      levels.add(item.level);
  }

  return [...levels].sort((left, right) => left - right);
}

export function listChapters(items: FloorAndChapter[]): string[] {
  const chapters: string[] = [];

  for (const item of items) {
    if (item.chapter && !chapters.includes(item.chapter))
      chapters.push(item.chapter);
  }

  return chapters;
}

export function filterByFloorAndChapter<T extends FloorAndChapter>(items: T[], filters: FloorChapterFilters): T[] {
  return items.filter((item) => {
    if (filters.chapter !== ALL_FILTER && item.chapter !== filters.chapter)
      return false;

    if (filters.level === ALL_FILTER)
      return true;

    if (filters.level === GLOBAL_LEVEL_FILTER)
      return item.level === null || item.level === undefined;

    return item.level === Number(filters.level);
  });
}
