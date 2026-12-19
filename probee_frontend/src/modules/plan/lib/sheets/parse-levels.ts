/** Lee los pisos que cubre una lámina tal como los escribe la persona: "2-14", "2 al 14", "-2, -1" o "1". */

export const MIN_SHEET_LEVEL = -20;
export const MAX_SHEET_LEVEL = 200;

const RANGE_PATTERN = /^(-?\d+)\s*(?:al|a|–|-)\s*(-?\d+)$/i;
const SINGLE_PATTERN = /^-?\d+$/;

export type ParsedLevels = { levels: number[]; error: null } | { levels: null; error: string };

export function parseLevels(text: string): ParsedLevels {
  const levels = new Set<number>();
  const parts = text.split(/[,;]/).map((part) => part.trim()).filter(Boolean);

  for (const part of parts) {
    const range = RANGE_PATTERN.exec(part);
    const [first, last] = range
      ? [Number(range[1]), Number(range[2])]
      : SINGLE_PATTERN.test(part) ? [Number(part), Number(part)] : [Number.NaN, Number.NaN];

    if (Number.isNaN(first))
      return { levels: null, error: `No se entiende «${part}». Escribe pisos como 2-14 o -2, -1.` };

    const [low, high] = first <= last ? [first, last] : [last, first];

    if (low < MIN_SHEET_LEVEL || high > MAX_SHEET_LEVEL)
      return { levels: null, error: `Los pisos van del ${MIN_SHEET_LEVEL} al ${MAX_SHEET_LEVEL}.` };

    for (let level = low; level <= high; level += 1)
      levels.add(level);
  }

  return { levels: [...levels].sort((a, b) => a - b), error: null };
}

/** Texto corto de los pisos de una lámina: "Pisos 2 al 14", "Subterráneos 2 y 1", "Piso 1". */
export function describeLevels(levels: readonly number[]): string {
  if (levels.length === 0)
    return "Sin pisos";

  const runs: [number, number][] = [];

  for (const level of [...levels].sort((a, b) => a - b)) {
    const run = runs[runs.length - 1];

    if (run && level === run[1] + 1)
      run[1] = level;
    else
      runs.push([level, level]);
  }

  return runs.map(([first, last]) => describeRun(first, last)).join(", ");
}

function describeRun(first: number, last: number): string {
  if (first === last)
    return first < 0 ? `Subterráneo ${Math.abs(first)}` : `Piso ${first}`;

  if (last < 0) {
    const joiner = first === last - 1 ? "y" : "al";

    return `Subterráneos ${Math.abs(first)} ${joiner} ${Math.abs(last)}`;
  }

  if (first >= 0)
    return `Pisos ${first} ${first === last - 1 ? "y" : "al"} ${last}`;

  return `Subterráneo ${Math.abs(first)} al piso ${last}`;
}

/** Texto editable de los pisos: [2..14] da "2-14" y [-2, -1, 1] da "-2--1, 1". */
export function formatLevelsInput(levels: readonly number[]): string {
  const runs: [number, number][] = [];

  for (const level of [...levels].sort((a, b) => a - b)) {
    const run = runs[runs.length - 1];

    if (run && level === run[1] + 1)
      run[1] = level;
    else
      runs.push([level, level]);
  }

  return runs.map(([first, last]) => (first === last ? `${first}` : `${first} al ${last}`)).join(", ");
}
