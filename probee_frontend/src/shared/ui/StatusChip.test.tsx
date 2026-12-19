import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StatusChip } from "./StatusChip";

describe("StatusChip", () => {
  it("shows only the status without notes", () => {
    render(<StatusChip status="en_revision" />);

    expect(screen.getByText("En revisión")).toBeInTheDocument();
  });

  it("shows the secondary notes next to the status", () => {
    render(<StatusChip status="atrasada" notes={["observada", "en_revision"]} />);

    expect(screen.getByText("Atrasada · observada · en revisión")).toBeInTheDocument();
  });
});
