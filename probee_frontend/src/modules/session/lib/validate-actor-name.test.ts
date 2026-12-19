import { validateActorName } from "./validate-actor-name";

describe("validateActorName", () => {
  it("accepts a first name with accents", () => {
    expect(validateActorName("José")).toBeNull();
  });

  it("rejects an empty name", () => {
    expect(validateActorName("   ")).toBe("Escribe tu nombre para continuar.");
  });

  it("rejects names longer than 40 characters", () => {
    expect(validateActorName("a".repeat(41))).toBe("Usa un máximo de 40 caracteres.");
  });

  it("rejects digits and symbols", () => {
    expect(validateActorName("Dani3")).toBe("Usa solo letras en tu nombre.");
  });
});
