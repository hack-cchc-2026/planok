import type { PlatformSession } from "@/types/platform";

const STORAGE_KEY = "probee.backoffice.session";

export function isSessionValid(
  session: Partial<PlatformSession> | null,
  now: number,
): session is PlatformSession {
  return Boolean(
    session
    && typeof session.accessToken === "string"
    && typeof session.expiresAt === "number"
    && session.expiresAt > now
    && session.admin?.email,
  );
}

export function readStoredSession(): PlatformSession | null {
  try {
    // sessionStorage: la sesión de administración no sobrevive al cierre de la pestaña.
    const rawValue = window.sessionStorage.getItem(STORAGE_KEY);
    if (!rawValue)
      return null;
    const session = JSON.parse(rawValue) as Partial<PlatformSession>;
    return isSessionValid(session, Date.now()) ? session : null;
  } catch {
    return null;
  }
}

export function writeStoredSession(session: PlatformSession): void {
  window.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(session));
}

export function clearStoredSession(): void {
  window.sessionStorage.removeItem(STORAGE_KEY);
}
