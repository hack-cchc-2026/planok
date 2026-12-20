import { fireEvent, render, screen } from "@testing-library/react";
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import { GenerateQualityCriteriaButton } from "./GenerateQualityCriteriaButton";

const generateQualityCriteria = vi.fn();

vi.mock("@/shared/lib/data-source", () => ({ useDataSource: () => ({ generateQualityCriteria }) }));

describe("GenerateQualityCriteriaButton", () => {
  beforeAll(() => {
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  beforeEach(() => vi.clearAllMocks());

  it("asks for the criteria and says how many work items got them", async () => {
    generateQualityCriteria.mockResolvedValue({ workItemsWithNewCriteria: 3, usedModel: true, warnings: [] });
    render(<GenerateQualityCriteriaButton />);

    fireEvent.click(screen.getByRole("button", { name: "Criterios de calidad con IA" }));

    expect(await screen.findByText("El asistente redactó criterios de calidad para 3 partidas.")).toBeTruthy();
    expect(screen.getByText(/Sugerido por IA/)).toBeTruthy();
  });

  it("shows the warning when the organization has no assistant", async () => {
    generateQualityCriteria.mockResolvedValue({
      workItemsWithNewCriteria: 0,
      usedModel: false,
      warnings: ["El asistente no está configurado en la organización."],
    });
    render(<GenerateQualityCriteriaButton />);

    fireEvent.click(screen.getByRole("button", { name: "Criterios de calidad con IA" }));

    expect(await screen.findByText(/No se agregaron criterios/)).toBeTruthy();
    expect(screen.getByText("El asistente no está configurado en la organización.")).toBeTruthy();
  });

  it("shows the error when the request fails", async () => {
    generateQualityCriteria.mockRejectedValue(new Error("Sin permiso"));
    render(<GenerateQualityCriteriaButton />);

    fireEvent.click(screen.getByRole("button", { name: "Criterios de calidad con IA" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Sin permiso");
  });
});
