const MAX_SLUG_LENGTH = 40;
export const SLUG_PATTERN = /^[a-z0-9](?:[a-z0-9-]{0,38}[a-z0-9])?$/;
export const RESERVED_SLUGS = new Set(["admin", "api", "app", "auth", "mcp", "oauth", "platform", "static", "www"]);

export function suggestSlug(name: string): string {
  return name
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, MAX_SLUG_LENGTH)
    .replace(/-+$/g, "");
}

export function validateSlug(slug: string): string | null {
  if (!slug)
    return "Escribe un identificador.";
  if (!SLUG_PATTERN.test(slug))
    return "Usa de 1 a 40 letras minúsculas, números o guiones, sin guion al inicio ni al final.";
  if (RESERVED_SLUGS.has(slug))
    return "Ese identificador está reservado. Elige otro.";
  return null;
}
