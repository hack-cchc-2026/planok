import type { Page } from "@playwright/test";

import { ACTOR_STORAGE_KEY } from "./audit-flow";

export const MAX_REPORT_PAGES = 2;
export const A4_FORMAT = "A4";

const PDF_PAGE_MARKER = /\/Type\s*\/Page(?!s)\b/g;

export async function signInAsClient(page: Page): Promise<void> {
  await page.addInitScript(
    ({ key, value }) => window.localStorage.setItem(key, value),
    { key: ACTOR_STORAGE_KEY, value: JSON.stringify({ role: "mandante", name: "Mandante E2E" }) },
  );
}

export function countPdfPages(pdf: Buffer): number {
  return pdf.toString("latin1").match(PDF_PAGE_MARKER)?.length ?? 0;
}
