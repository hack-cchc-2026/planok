"use client";

import {
  createContext,
  useContext,
  useState,
  type ReactNode,
} from "react";
import { createPortal } from "react-dom";

interface SecondarySidebarContextValue {
  slotElement: HTMLDivElement | null;
  setSlotElement: (element: HTMLDivElement | null) => void;
}

const SecondarySidebarContext = createContext<SecondarySidebarContextValue | null>(null);

interface SecondarySidebarProviderProps {
  children: ReactNode;
}

export function SecondarySidebarProvider({ children }: SecondarySidebarProviderProps) {
  const [slotElement, setSlotElement] = useState<HTMLDivElement | null>(null);

  return (
    <SecondarySidebarContext.Provider value={{ slotElement, setSlotElement }}>
      {children}
    </SecondarySidebarContext.Provider>
  );
}

function useSecondarySidebar(): SecondarySidebarContextValue {
  const context = useContext(SecondarySidebarContext);

  if (!context)
    throw new Error("useSecondarySidebar must be used inside SecondarySidebarProvider");

  return context;
}

export function SecondarySidebarSlot() {
  const { setSlotElement } = useSecondarySidebar();

  return <div ref={setSlotElement} className="hidden shrink-0 md:flex" />;
}

interface SecondarySidebarPortalProps {
  children: ReactNode;
}

export function SecondarySidebarPortal({ children }: SecondarySidebarPortalProps) {
  const { slotElement } = useSecondarySidebar();

  if (!slotElement)
    return null;

  return createPortal(children, slotElement);
}
