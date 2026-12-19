import type { Session } from "@/types";

const STORAGE_KEY = "probee.session";

export function isSessionValid(session: Partial<Session> | null, now: number): session is Session {
  return Boolean(
    session
    && typeof session.accessToken === "string"
    && typeof session.expiresAt === "number"
    && session.expiresAt > now
    && session.user?.tenant?.slug,
  );
}

export function readStoredSession(): Session | null {
  try {
    const rawValue = window.localStorage.getItem(STORAGE_KEY);
    if (!rawValue)
      return null;

    const session = JSON.parse(rawValue) as Partial<Session>;
    return isSessionValid(session, Date.now()) ? session : null;
  } catch {
    return null;
  }
}

export function writeStoredSession(session: Session): void {
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
}

export function clearStoredSession(): void {
  window.localStorage.removeItem(STORAGE_KEY);
}
