import { describe, expect, it } from "vitest";
import { NAVIGATION_ITEMS } from "./navigation-items";

describe("NAVIGATION_ITEMS", () => {
  it("makes the review entry available for the reviewer", () => {
    const reviewItem = NAVIGATION_ITEMS.revisor.find((item) => item.href === "/review");

    expect(reviewItem?.isAvailable).toBe(true);
  });

  it("does not offer the review entry to other roles", () => {
    expect(NAVIGATION_ITEMS.auditor.some((item) => item.href === "/review")).toBe(false);
    expect(NAVIGATION_ITEMS.mandante.some((item) => item.href === "/review")).toBe(false);
  });

  it("makes the report entry available for the client and the reviewer", () => {
    const clientItem = NAVIGATION_ITEMS.mandante.find((item) => item.href === "/report");
    const reviewerItem = NAVIGATION_ITEMS.revisor.find((item) => item.href === "/report");

    expect(clientItem?.isAvailable).toBe(true);
    expect(reviewerItem?.isAvailable).toBe(true);
  });

  it("does not offer the report entry to the auditor", () => {
    expect(NAVIGATION_ITEMS.auditor.some((item) => item.href === "/report")).toBe(false);
  });
});
