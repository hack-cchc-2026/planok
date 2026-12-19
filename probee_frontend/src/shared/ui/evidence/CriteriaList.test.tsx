import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CriteriaList } from "./CriteriaList";

describe("CriteriaList", () => {
  it("shows where an accepted criterion came from", () => {
    render(
      <CriteriaList
        criteria={["8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01", "Muros aplomados"]}
        criteriaMet={null}
        sources={{ "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01": "ELE-01 · EL-TABL" }}
      />,
    );

    expect(screen.getByTitle("Origen: ELE-01 · EL-TABL")).toHaveTextContent("ELE-01");
    expect(screen.getAllByTitle(/^Origen:/)).toHaveLength(1);
  });
});
