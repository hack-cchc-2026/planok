export interface ClientConfig {
  id: string;
  name: string;
  steps: string[];
  snippet?: string;
}

export function buildClientConfigs(mcpUrl: string): ClientConfig[] {
  return [
    {
      id: "claude-code",
      name: "Claude Code",
      steps: ["Ejecuta este comando en tu terminal.", "Escribe /mcp en Claude Code y elige «probee» para iniciar sesión."],
      snippet: `claude mcp add --transport http probee ${mcpUrl}`,
    },
    {
      id: "claude-ai",
      name: "Claude (web o escritorio)",
      steps: [
        "Abre Configuración → Conectores → Agregar conector personalizado.",
        `Pega la URL ${mcpUrl} y presiona Conectar.`,
      ],
    },
    {
      id: "vscode",
      name: "VS Code (Copilot)",
      steps: ["Crea .vscode/mcp.json con este contenido y presiona «Start» sobre el servidor."],
      snippet: JSON.stringify({ servers: { probee: { type: "http", url: mcpUrl } } }, null, 2),
    },
    {
      id: "cursor",
      name: "Cursor",
      steps: ["Agrega esto a ~/.cursor/mcp.json y conecta el servidor desde la configuración de MCP."],
      snippet: JSON.stringify({ mcpServers: { probee: { url: mcpUrl } } }, null, 2),
    },
  ];
}
