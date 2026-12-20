import type { PaymentStatementLine } from "@/types";

export interface ChapterGroup {
  chapter: string;
  lines: PaymentStatementLine[];
  contractedAmount: number;
  accumulatedAmount: number;
  previousAmount: number;
  periodAmount: number;
  pendingAmount: number;
}

const WITHOUT_CHAPTER = "Sin capítulo";

/** Agrupa las líneas por capítulo, en el orden en que llegan (ya vienen ordenadas por EDT). */
export function groupLinesByChapter(lines: PaymentStatementLine[]): ChapterGroup[] {
  const groups = new Map<string, ChapterGroup>();

  for (const line of lines) {
    const chapter = line.chapter ?? WITHOUT_CHAPTER;
    const group = groups.get(chapter) ?? {
      chapter,
      lines: [],
      contractedAmount: 0,
      accumulatedAmount: 0,
      previousAmount: 0,
      periodAmount: 0,
      pendingAmount: 0,
    };

    group.lines.push(line);
    group.contractedAmount += line.contractedAmount;
    group.accumulatedAmount += line.accumulatedAmount;
    group.previousAmount += line.previousAmount;
    group.periodAmount += line.periodAmount;
    group.pendingAmount += line.pendingAmount;
    groups.set(chapter, group);
  }

  return [...groups.values()];
}
