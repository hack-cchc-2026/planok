"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { PlatformApi } from "@/shared/lib/api";
import type { PlatformSession } from "@/types/platform";
import { clearStoredSession, readStoredSession, writeStoredSession } from "./session-storage";

interface SessionContextValue {
  session: PlatformSession | null;
  api: PlatformApi | null;
  isReady: boolean;
  signIn: (session: PlatformSession) => void;
  signOut: () => void;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<PlatformSession | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    setSession(readStoredSession());
    setIsReady(true);
  }, []);

  const signOut = useCallback(() => {
    clearStoredSession();
    setSession(null);
  }, []);

  useEffect(() => {
    if (!session)
      return;
    const timeoutId = window.setTimeout(signOut, Math.max(session.expiresAt - Date.now(), 0));
    return () => window.clearTimeout(timeoutId);
  }, [session, signOut]);

  const signIn = useCallback((nextSession: PlatformSession) => {
    writeStoredSession(nextSession);
    setSession(nextSession);
  }, []);

  const api = useMemo(
    () => (session ? new PlatformApi(session.accessToken, signOut) : null),
    [session, signOut],
  );

  const value = useMemo(
    () => ({ session, api, isReady, signIn, signOut }),
    [session, api, isReady, signIn, signOut],
  );

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): SessionContextValue {
  const context = useContext(SessionContext);
  if (!context)
    throw new Error("useSession must be used inside SessionProvider");
  return context;
}

export function usePlatformApi(): PlatformApi {
  const { api } = useSession();
  if (!api)
    throw new Error("usePlatformApi requires an active session");
  return api;
}
