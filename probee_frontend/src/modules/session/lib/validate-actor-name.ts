import { MAX_ACTOR_NAME_LENGTH } from "./session-constants";

const NAME_PATTERN = /^[\p{L}][\p{L} '-]*$/u;

export function validateActorName(rawName: string): string | null {
  const name = rawName.trim();

  if (!name)
    return "Escribe tu nombre para continuar.";

  if (name.length > MAX_ACTOR_NAME_LENGTH)
    return `Usa un máximo de ${MAX_ACTOR_NAME_LENGTH} caracteres.`;

  if (!NAME_PATTERN.test(name))
    return "Usa solo letras en tu nombre.";

  return null;
}
