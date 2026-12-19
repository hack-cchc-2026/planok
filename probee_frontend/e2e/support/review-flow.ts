import { expect, type Page } from "@playwright/test";
import { ACTOR_STORAGE_KEY } from "./audit-flow";

export const REVIEWER_ROLE_HEADERS = { "X-Role": "revisor", "X-Name": "Revisor E2E" };

export const FLAGGED_EVIDENCE_ID = "E5";
export const FLAGGED_WORK_ITEM_ID = "P07";
export const CLEAN_EVIDENCE_ID = "E4";
export const REJECTION_REASON_REQUIRED_TEXT = "Escribe el motivo del rechazo para continuar.";

export async function signInAsReviewer(page: Page): Promise<void> {
  await page.addInitScript(
    ({ key, value }) => window.localStorage.setItem(key, value),
    { key: ACTOR_STORAGE_KEY, value: JSON.stringify({ role: "revisor", name: "Revisor E2E" }) },
  );
}

export async function openEvidenceReview(page: Page, evidenceId: string): Promise<void> {
  await page.goto(`/review?evidence=${evidenceId}`);

  await expect(page.getByRole("dialog")).toBeVisible();
  await expect(page.getByRole("button", { name: "Confirmar" })).toBeVisible();
}

export async function expectWorkItemStatus(
  page: Page,
  workItemId: string,
  statusLabel: string,
): Promise<void> {
  await page.goto(`/plan?workItem=${workItemId}`);

  await expect(page.getByRole("dialog").getByText(statusLabel, { exact: true }).first()).toBeVisible();
}
