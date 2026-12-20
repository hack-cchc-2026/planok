import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { PaymentStatement } from "@/types";

import { PaymentStatementSignatures } from "./PaymentStatementSignatures";

describe("PaymentStatementSignatures", () => {
  it("shows the company next to each name", () => {
    const statement = {
      status: "aprobado",
      preparedBy: "Carlos Constructora",
      preparedByCompany: "Constructora demo",
      preparedAt: "2026-12-18T10:00:00Z",
      submittedBy: "Carlos Constructora",
      submittedByCompany: "Constructora demo",
      submittedAt: "2026-12-18T11:00:00Z",
      reviewedBy: "Marta Mandante",
      reviewedByCompany: null,
      reviewedAt: "2026-12-19T09:00:00Z",
    } as PaymentStatement;

    render(<PaymentStatementSignatures statement={statement} />);

    expect(screen.getAllByText("Carlos Constructora (Constructora demo)")).toHaveLength(2);
    expect(screen.getByText("Marta Mandante")).toBeTruthy();
  });
});
