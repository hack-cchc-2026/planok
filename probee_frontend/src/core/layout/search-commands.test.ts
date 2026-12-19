import { searchCommands, type Command } from "./search-commands";

const COMMANDS: Command[] = [
  { id: "page-plan", group: "Páginas", label: "Plano", hint: "Ir al plano", href: "/plan" },
  { id: "P04", group: "Partidas", label: "Luminarias de platea", hint: "Platea", href: "/plan?workItem=P04" },
  { id: "P11", group: "Partidas", label: "Tomacorrientes", hint: "Escenario", href: "/plan?workItem=P11" },
];

describe("searchCommands", () => {
  it("returns the first commands for an empty query", () => {
    expect(searchCommands(COMMANDS, "  ")).toHaveLength(3);
  });

  it("matches ignoring case and accents", () => {
    const results = searchCommands(COMMANDS, "ESCENARIÓ".replace("Ó", "O"));

    expect(results.map((command) => command.id)).toEqual(["P11"]);
  });

  it("matches by identifier", () => {
    expect(searchCommands(COMMANDS, "p04")[0]?.id).toBe("P04");
  });

  it("respects the limit", () => {
    expect(searchCommands(COMMANDS, "", 2)).toHaveLength(2);
  });
});
