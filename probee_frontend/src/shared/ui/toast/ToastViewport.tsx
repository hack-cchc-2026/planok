"use client";

import { CheckCircle2, Info, X, XCircle, type LucideIcon } from "lucide-react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";

import { cn } from "../../lib/utils";
import type { ToastItem, ToastTone } from "./toast-types";

const TONE_ICONS: Record<ToastTone, LucideIcon> = {
  info: Info,
  success: CheckCircle2,
  error: XCircle,
};

const TONE_ICON_CLASSES: Record<ToastTone, string> = {
  info: "bg-brand-50 text-brand-700 ring-brand-600/15",
  success: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  error: "bg-red-50 text-red-700 ring-red-600/20",
};

interface ToastViewportProps {
  toasts: ToastItem[];
  onDismiss: (toastId: string) => void;
}

export function ToastViewport({ toasts, onDismiss }: ToastViewportProps) {
  const [isMounted, setIsMounted] = useState(false);
  const shouldReduceMotion = useReducedMotion();

  useEffect(() => setIsMounted(true), []);

  if (!isMounted)
    return null;

  return createPortal(
    <div
      aria-live="polite"
      className="pointer-events-none fixed inset-x-4 top-[calc(4.5rem+env(safe-area-inset-top))] z-[60] flex flex-col items-stretch gap-3 sm:inset-x-auto sm:right-6 sm:w-96"
    >
      <AnimatePresence initial={false}>
        {toasts.map((toast) => {
          const Icon = TONE_ICONS[toast.tone];

          return (
            <motion.div
              key={toast.id}
              role="status"
              layout={!shouldReduceMotion}
              initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: -12, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: -8, scale: 0.98 }}
              transition={{ duration: 0.18, ease: "easeOut" }}
              className="pointer-events-auto flex items-start gap-3 rounded-2xl border border-line/10 bg-elevated p-4 shadow-menu"
            >
              <span className={cn("flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ring-1 ring-inset", TONE_ICON_CLASSES[toast.tone])}>
                <Icon className="h-5 w-5" aria-hidden />
              </span>
              <div className="flex min-w-0 flex-1 flex-col gap-0.5 pt-1">
                <p className="text-base font-semibold text-content-strong md:text-sm">{toast.title}</p>
                {toast.message && (
                  <p className="text-base text-content-muted md:text-sm">{toast.message}</p>
                )}
              </div>
              <button
                type="button"
                aria-label="Cerrar aviso"
                onClick={() => onDismiss(toast.id)}
                className="-mr-2 -mt-2 flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-content-muted outline-none transition-colors hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent"
              >
                <X className="h-4 w-4" aria-hidden />
              </button>
            </motion.div>
          );
        })}
      </AnimatePresence>
    </div>,
    document.body,
  );
}
