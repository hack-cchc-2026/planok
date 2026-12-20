import { describe, expect, it } from "vitest";

import type { ProjectSummary } from "@/types";

import { buildProjectChanges } from "./build-project-changes";

const PROJECT: ProjectSummary = {
  id: "p1",
  name: "Teatro Norte",
  status: "borrador",
  cutoffDate: null,
  address: "Av. Matta 123",
  startDate: "2027-01-05",
  endDate: null,
};

describe("buildProjectChanges", () => {
  it("sends only the fields that changed", () => {
    const changes = buildProjectChanges(PROJECT, {
      name: " Teatro Norte ",
      address: "Av. Matta 123",
      startDate: "2027-01-05",
      endDate: "2027-06-30",
      cutoffDate: "",
    });

    expect(changes).toEqual({ endDate: "2027-06-30" });
  });

  it("clears an optional field left empty and renames the project", () => {
    const changes = buildProjectChanges(PROJECT, {
      name: "Teatro Sur",
      address: "  ",
      startDate: "2027-01-05",
      endDate: "",
      cutoffDate: "2027-02-01",
    });

    expect(changes).toEqual({ name: "Teatro Sur", address: null, cutoffDate: "2027-02-01" });
  });

  it("sends the payment mode only when it changes", () => {
    const values = { name: "Teatro Norte", address: "Av. Matta 123", startDate: "2027-01-05", endDate: "", cutoffDate: "" };

    expect(buildProjectChanges(PROJECT, { ...values, paymentMode: "hito" })).toEqual({});
    expect(buildProjectChanges(PROJECT, { ...values, paymentMode: "parcial" })).toEqual({ paymentMode: "parcial" });
  });
});
