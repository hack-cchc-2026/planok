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
import type { Session, SessionUser } from "@/types";
import {
  clearStoredSession,
  readStoredSession,
  writeStoredSession,
} from "./session-storage";

interface SessionContextValue {
  session: Session | null;
  user: SessionUser | null;
  isReady: boolean;
  signIn: (session: Session) => void;
  updateUser: (user: SessionUser) => void;
  signOut: () => void;
}

const SessionContext = createContext<SessionContextValue | null>(null);

interface SessionProviderProps {
  children: ReactNode;
}

export function SessionProvider({ children }: SessionProviderProps) {
  const [session, setSession] = useState<Session | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    setSession(readStoredSession());
    setIsReady(true);
  }, []);

  useEffect(() => {
    if (!session)
      return;

    const remainingMs = session.expiresAt - Date.now();
    const timeoutId = window.setTimeout(() => {
      clearStoredSession();
      setSession(null);
    }, Math.max(remainingMs, 0));

    return () => window.clearTimeout(timeoutId);
  }, [session]);

  const signIn = useCallback((nextSession: Session) => {
    writeStoredSession(nextSession);
    setSession(nextSession);
  }, []);

  const updateUser = useCallback((user: SessionUser) => {
    setSession((current) => {
      if (!current)
        return current;
      const nextSession = { ...current, user };
      writeStoredSession(nextSession);
      return nextSession;
    });
  }, []);

  const signOut = useCallback(() => {
    clearStoredSession();
    setSession(null);
  }, []);

  const value = useMemo(
    () => ({ session, user: session?.user ?? null, isReady, signIn, updateUser, signOut }),
    [session, isReady, signIn, updateUser, signOut],
  );

  return (
    <SessionContext.Provider value={value}>{children}</SessionContext.Provider>
  );
}

export function useSession(): SessionContextValue {
  const context = useContext(SessionContext);
  if (!context)
    throw new Error("useSession must be used inside SessionProvider");
  return context;
}
