import { expect, test } from "@playwright/test";
import { resetSeed, signInAsAuditor } from "./support/audit-flow";
import {
  CLEAN_EVIDENCE_ID,
  expectWorkItemStatus,
  FLAGGED_EVIDENCE_ID,
  FLAGGED_WORK_ITEM_ID,
  openEvidenceReview,
  REJECTION_REASON_REQUIRED_TEXT,
  REVIEWER_ROLE_HEADERS,
  signInAsReviewer,
} from "./support/review-flow";

test.describe("revisar evidencia", () => {
  test.beforeEach(async ({ page }) => {
    await signInAsReviewer(page);
    await resetSeed(page);
  });

  test("confirmar una evidencia con advertencias cambia el estado de la partida", async ({ page }) => {
    await expectWorkItemStatus(page, FLAGGED_WORK_ITEM_ID, "En revisión");

    await openEvidenceReview(page, FLAGGED_EVIDENCE_ID);
    await page.getByRole("button", { name: "Confirmar", exact: true }).click();
    await page.getByRole("button", { name: "Confirmar de todos modos" }).click();

    await expect(page.getByText(/Verificada por Revisor E2E/)).toBeVisible();

    await expectWorkItemStatus(page, FLAGGED_WORK_ITEM_ID, "Cumplida");
  });

  test("reabrir una evidencia confirmada devuelve la partida a revisión", async ({ page }) => {
    await openEvidenceReview(page, FLAGGED_EVIDENCE_ID);
    await page.getByRole("button", { name: "Confirmar", exact: true }).click();
    await page.getByRole("button", { name: "Confirmar de todos modos" }).click();
    await page.getByRole("button", { name: "Reabrir" }).click();

    await expect(page.getByRole("button", { name: "Confirmar", exact: true })).toBeVisible();

    await expectWorkItemStatus(page, FLAGGED_WORK_ITEM_ID, "En revisión");
  });

  test("una evidencia con advertencias exige la segunda confirmación", async ({ page }) => {
    await openEvidenceReview(page, FLAGGED_EVIDENCE_ID);
    await page.getByRole("button", { name: "Confirmar", exact: true }).click();

    await expect(page.getByText(/Esta evidencia tiene advertencias: Fuera de zona/)).toBeVisible();
    await expect(page.getByText(/Verificada por/)).toHaveCount(0);

    await page.getByRole("button", { name: "Volver" }).click();

    await expect(page.getByRole("button", { name: "Confirmar", exact: true })).toBeVisible();
    await expect(page.getByText(/Verificada por/)).toHaveCount(0);
  });

  test("una evidencia sin advertencias se confirma sin segunda confirmación", async ({ page }) => {
    await openEvidenceReview(page, CLEAN_EVIDENCE_ID);
    await page.getByRole("button", { name: "Confirmar", exact: true }).click();

    await expect(page.getByText(/Verificada por Revisor E2E/)).toBeVisible();
    await expect(page.getByText(/Esta evidencia tiene advertencias/)).toHaveCount(0);
  });

  test("T6: rechazar sin motivo no procede", async ({ page }) => {
    await openEvidenceReview(page, FLAGGED_EVIDENCE_ID);
    await page.getByRole("button", { name: "Rechazar", exact: true }).click();

    await expect(page.getByText(REJECTION_REASON_REQUIRED_TEXT)).toBeVisible();
    await expect(page.getByRole("button", { name: "Rechazar evidencia" })).toBeDisabled();

    await page.getByLabel("Motivo del rechazo").fill("   ");

    await expect(page.getByRole("button", { name: "Rechazar evidencia" })).toBeDisabled();

    const response = await page.request.patch(`/api/evidences/${FLAGGED_EVIDENCE_ID}`, {
      headers: REVIEWER_ROLE_HEADERS,
      data: { status: "rechazada", rejectionReason: "" },
    });
    const body = (await response.json()) as { field?: string };

    expect(response.status()).toBe(400);
    expect(body.field).toBe("rejectionReason");

    await expectWorkItemStatus(page, FLAGGED_WORK_ITEM_ID, "En revisión");
  });

  test("rechazar con motivo deja la evidencia rechazada y la partida sin cumplir", async ({ page }) => {
    await openEvidenceReview(page, FLAGGED_EVIDENCE_ID);
    await page.getByRole("button", { name: "Rechazar", exact: true }).click();
    await page.getByLabel("Motivo del rechazo").fill("La foto no muestra la partida");
    await page.getByRole("button", { name: "Rechazar evidencia" }).click();

    await expect(page.getByText("Motivo del rechazo: La foto no muestra la partida")).toBeVisible();
    await expect(page.getByRole("button", { name: "Reabrir" })).toBeVisible();

    await expectWorkItemStatus(page, FLAGGED_WORK_ITEM_ID, "Pendiente");
  });
});

test.describe("acceso a la revisión", () => {
  test("el auditor no ve la pantalla de revisión", async ({ page }) => {
    await signInAsAuditor(page);
    await page.goto("/review");

    await expect(page.getByText("Solo para revisores")).toBeVisible();
  });
});
