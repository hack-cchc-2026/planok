import { expect, test } from "@playwright/test";

import { signInAsAuditor } from "./support/audit-flow";
import {
  A4_FORMAT,
  countPdfPages,
  MAX_REPORT_PAGES,
  signInAsClient,
} from "./support/report-flow";

test.describe("informe imprimible", () => {
  test.beforeEach(async ({ page }) => {
    await signInAsClient(page);
  });

  test("T10: el informe impreso en A4 cabe en dos páginas", async ({ page }) => {
    await page.goto("/report");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.getByRole("article", { name: "Página 2: respaldo" })).toBeVisible();
    await page.emulateMedia({ media: "print" });

    const pdf = await page.pdf({ format: A4_FORMAT, printBackground: true, preferCSSPageSize: true });

    const pageCount = countPdfPages(pdf);
    expect(pageCount).toBeGreaterThanOrEqual(1);
    expect(pageCount).toBeLessThanOrEqual(MAX_REPORT_PAGES);
  });

  test("al imprimir no aparecen el menú ni los botones", async ({ page }) => {
    await page.goto("/report");
    await expect(page.getByRole("button", { name: "Imprimir" })).toBeVisible();
    await page.emulateMedia({ media: "print" });

    await expect(page.getByRole("button", { name: "Imprimir" })).toBeHidden();
    await expect(page.getByRole("navigation", { name: "Navegación principal" })).toBeHidden();
    await expect(page.getByRole("banner")).toBeHidden();
  });
});

test.describe("acceso al informe", () => {
  test("el auditor no ve el informe", async ({ page }) => {
    await signInAsAuditor(page);
    await page.goto("/report");

    await expect(page.getByText("Solo para mandantes y revisores")).toBeVisible();
  });
});
