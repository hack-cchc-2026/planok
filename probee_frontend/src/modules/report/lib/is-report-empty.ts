import type { Report } from "@/types";

export function isReportEmpty(report: Report): boolean {
  const totalWorkItems = Object.values(report.statusCounts).reduce((sum, count) => sum + count, 0);

  return totalWorkItems === 0;
}
