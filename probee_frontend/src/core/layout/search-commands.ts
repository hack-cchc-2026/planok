export interface Command {
  id: string;
  group: "Páginas" | "Partidas";
  label: string;
  hint: string;
  href: string;
}

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function searchCommands(commands: Command[], query: string, limit = 8): Command[] {
  const normalizedQuery = normalize(query.trim());

  if (!normalizedQuery)
    return commands.slice(0, limit);

  return commands
    .filter((command) => normalize(`${command.label} ${command.hint} ${command.id}`).includes(normalizedQuery))
    .slice(0, limit);
}
