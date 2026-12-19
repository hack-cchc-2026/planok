import { describe, expect, it } from "vitest";

import { formatProjectName } from "./format-project-name";

describe("formatProjectName", () => {
  it("muestra solo el nombre de un proyecto activo", () => {
    expect(formatProjectName({ name: "Auditorio", status: "activo" })).toBe("Auditorio");
  });

  it("agrega el estado de un borrador o un archivado", () => {
    expect(formatProjectName({ name: "Teatro Norte", status: "borrador" })).toBe("Teatro Norte (borrador)");
    expect(formatProjectName({ name: "Bodega", status: "archivado" })).toBe("Bodega (archivado)");
  });
});
