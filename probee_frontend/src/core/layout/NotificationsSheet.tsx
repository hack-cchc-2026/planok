"use client";

import { useEffect, useId, useRef, useState, type ReactNode, type RefObject } from "react";
import { createPortal } from "react-dom";

import { AlertsPanel } from "./AlertsPanel";
import type { Alert } from "./build-alerts";

interface NotificationsSheetProps {
  isOpen: boolean;
  alerts: Alert[];
  onClose: () => void;
  returnFocusRef?: RefObject<HTMLElement | null>;
}

export function NotificationsSheet({
  isOpen,
  alerts,
  onClose,
  returnFocusRef,
}: NotificationsSheetProps) {
  const panelRef = useRef<HTMLDivElement>(null);
  const titleId = useId();

  useEffect(() => {
    if (!isOpen)
      return;

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        onClose();
        returnFocusRef?.current?.focus();
      }
    }

    document.addEventListener("keydown", handleKeyDown);
    panelRef.current?.focus();

    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose, returnFocusRef]);

  if (!isOpen)
    return null;

  return (
    <SheetPortal>
      <div className="fixed inset-0 z-40 md:hidden" role="presentation">
        <button
          type="button"
          aria-label="Cerrar"
          tabIndex={-1}
          onClick={() => {
            onClose();
            returnFocusRef?.current?.focus();
          }}
          className="absolute inset-0 bg-black/40"
        />

        <div
          ref={panelRef}
          role="dialog"
          aria-modal="true"
          aria-labelledby={titleId}
          tabIndex={-1}
          className="dark absolute inset-x-0 bottom-0 rounded-t-2xl border-t border-line/10 bg-elevated p-4 pb-[calc(1rem+env(safe-area-inset-bottom))] text-content shadow-menu outline-none motion-safe:animate-rise-in"
        >
          <div aria-hidden className="mx-auto mb-3 h-1 w-10 rounded-full bg-line/20" />
          <span id={titleId} className="sr-only">Notificaciones</span>

          <AlertsPanel alerts={alerts} />
        </div>
      </div>
    </SheetPortal>
  );
}

function SheetPortal({ children }: { children: ReactNode }) {
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  if (!isMounted)
    return null;

  return createPortal(children, document.body);
}
