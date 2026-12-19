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

import type { Actor } from "@/types";

import {
  clearStoredActor,
  readStoredActor,
  writeStoredActor,
} from "./session-storage";

interface SessionContextValue {
  actor: Actor | null;
  isReady: boolean;
  signIn: (actor: Actor) => void;
  signOut: () => void;
}

const SessionContext = createContext<SessionContextValue | null>(null);

interface SessionProviderProps {
  children: ReactNode;
}

export function SessionProvider({ children }: SessionProviderProps) {
  const [actor, setActor] = useState<Actor | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    setActor(readStoredActor());
    setIsReady(true);
  }, []);

  const signIn = useCallback((nextActor: Actor) => {
    writeStoredActor(nextActor);
    setActor(nextActor);
  }, []);

  const signOut = useCallback(() => {
    clearStoredActor();
    setActor(null);
  }, []);

  const value = useMemo(
    () => ({ actor, isReady, signIn, signOut }),
    [actor, isReady, signIn, signOut],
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
