import type { Actor } from "@/types";

import { ROLES } from "../constants";

const STORAGE_KEY = "probee.actor";

export function readStoredActor(): Actor | null {
  try {
    const rawValue = window.localStorage.getItem(STORAGE_KEY);

    if (!rawValue)
      return null;

    const actor = JSON.parse(rawValue) as Partial<Actor>;
    const hasValidRole = ROLES.includes(actor.role as Actor["role"]);

    if (!hasValidRole || !actor.name)
      return null;

    return actor as Actor;
  } catch {
    return null;
  }
}

export function writeStoredActor(actor: Actor): void {
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(actor));
}

export function clearStoredActor(): void {
  window.localStorage.removeItem(STORAGE_KEY);
}
