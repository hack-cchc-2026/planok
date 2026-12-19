import { expect, type Page } from "@playwright/test";

import { buildTestPhoto } from "./build-test-photo";

export const ACTOR_STORAGE_KEY = "probee.actor";
export const CONFIRMATION_TEXT = "La evidencia quedó pendiente de revisión";

export async function signInAsAuditor(page: Page): Promise<void> {
  await page.addInitScript(
    ({ key, value }) => window.localStorage.setItem(key, value),
    { key: ACTOR_STORAGE_KEY, value: JSON.stringify({ role: "auditor", name: "Auditor E2E" }) },
  );
}

export async function resetSeed(page: Page): Promise<void> {
  const response = await page.request.post("/api/seed/reset", {
    headers: { "X-Role": "auditor", "X-Name": "Auditor E2E" },
  });

  expect(response.ok()).toBeTruthy();
}

export async function registerEvidence(
  page: Page,
  workItemId: string,
  photoSeed: number,
): Promise<void> {
  await page.goto(`/audit?workItem=${workItemId}`);
  await expect(page.getByRole("button", { name: "Guardar evidencia" })).toBeVisible();

  const photo = await buildTestPhoto(page, photoSeed);

  await page.getByTestId("gallery-input").setInputFiles({
    name: "obra.jpg",
    mimeType: "image/jpeg",
    buffer: photo,
  });
  await expect(page.getByRole("img", { name: "Foto 1" })).toBeVisible();
  await page.getByRole("button", { name: "Cumple", exact: true }).click();
  await page.getByRole("button", { name: "Guardar evidencia" }).click();
  await expect(page.getByText(CONFIRMATION_TEXT)).toBeVisible();
}
