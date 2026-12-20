import { render, screen } from "@testing-library/react";
import { beforeAll, describe, expect, it, vi } from "vitest";

import type { CaptureDetails } from "../lib/capture-api";

import { CaptureView } from "./CaptureView";

const details: CaptureDetails = {
  status: "pending",
  organization: "Demo",
  project: { id: "PR-1", name: "Edificio Mirador Los Aromos" },
  userName: "Daniela",
  workItem: {
    id: "P052",
    name: "Instalaciones embutidas piso 5",
    criteria: ["8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01", "94 enchufes instalados según ELE-01"],
    criteriaSources: { "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01": "ELE-01 · EL-TABL" },
  },
  result: "cumple",
  criteriaMet: ["8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01"],
  comment: "",
  expiresAt: "2026-12-20T01:00:00Z",
  evidenceId: null,
  maxVideos: 2,
  preloadedMedia: 0,
};

vi.mock("../lib/capture-api", async (original) => ({
  ...(await original<typeof import("../lib/capture-api")>()),
  readCaptureToken: () => "token",
  fetchCapture: vi.fn(async () => details),
}));
vi.mock("@/modules/audit/lib", async (original) => ({
  ...(await original<typeof import("@/modules/audit/lib")>()),
  readPosition: vi.fn(async () => null),
}));

beforeAll(() => {
  window.matchMedia ??= ((query: string) => ({ matches: false, media: query, addEventListener() {}, removeEventListener() {} })) as unknown as typeof window.matchMedia;
});

describe("CaptureView", () => {
  it("muestra los criterios de la partida con su origen y marca los que se cumplen", async () => {
    render(<CaptureView />);

    const section = await screen.findByRole("region", { name: "Criterios de calidad" });
    expect(section).toHaveTextContent("8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01");
    expect(section).toHaveTextContent("94 enchufes instalados según ELE-01");
    expect(screen.getByTitle("Origen: ELE-01 · EL-TABL")).toHaveTextContent("ELE-01");
    expect(screen.getAllByText("Cumple", { selector: ".sr-only" })).toHaveLength(1);
    expect(screen.getAllByText("Sin verificar", { selector: ".sr-only" })).toHaveLength(1);
  });
});
