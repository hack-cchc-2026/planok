import { expect, test } from "@playwright/test";

import {
  CONFIRMATION_TEXT,
  registerEvidence,
  resetSeed,
  signInAsAuditor,
} from "./support/audit-flow";

const GEOFENCE_CENTER = { latitude: -33.407028, longitude: -70.560556 };

test.describe("auditar con ubicación permitida", () => {
  test.use({ geolocation: GEOFENCE_CENTER, permissions: ["geolocation"] });

  test.beforeEach(async ({ page }) => {
    await signInAsAuditor(page);
    await resetSeed(page);
  });

  test("T4: registra una evidencia pendiente sin advertencias", async ({ page }) => {
    await registerEvidence(page, "P01", 1);

    await expect(page.getByText(CONFIRMATION_TEXT)).toBeVisible();
    await expect(page.getByText("Se detectaron advertencias")).toHaveCount(0);
    await expect(page.getByRole("link", { name: "Ver en el plano" })).toBeVisible();
  });

  test("T7: la misma foto en otra partida produce foto repetida", async ({ page }) => {
    await registerEvidence(page, "P01", 7);
    await registerEvidence(page, "P02", 7);

    await expect(page.getByText("Se detectaron advertencias")).toBeVisible();
    await expect(page.getByText("Foto repetida")).toBeVisible();
  });
});

test.describe("auditar con ubicación negada", () => {
  test.use({ permissions: [] });

  test.beforeEach(async ({ page }) => {
    await signInAsAuditor(page);
    await resetSeed(page);
  });

  test("T8: sin ubicación el flujo continúa y se marca la advertencia", async ({ page }) => {
    await registerEvidence(page, "P03", 3);

    await expect(page.getByText("Sin ubicación").first()).toBeVisible();
  });
});
