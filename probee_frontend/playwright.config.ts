import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  timeout: 60_000,
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:3010",
    channel: "chrome",
    viewport: { width: 390, height: 844 },
    hasTouch: true,
  },
});
