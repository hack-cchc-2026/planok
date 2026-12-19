import { buildClientConfigs } from "./build-client-configs";

describe("buildClientConfigs", () => {
  it("uses the tenant url in every client and never asks for a token", () => {
    const configs = buildClientConfigs("https://probee.cl/mcp/demo");

    expect(configs.map((config) => config.id)).toEqual(["claude-code", "claude-ai", "vscode", "cursor"]);
    for (const config of configs) {
      const text = `${config.steps.join(" ")} ${config.snippet ?? ""}`;
      expect(text).toContain("https://probee.cl/mcp/demo");
      expect(text.toLowerCase()).not.toMatch(/token|api.?key|bearer/);
    }
  });
});
