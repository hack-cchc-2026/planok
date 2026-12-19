"use client";

import { X } from "lucide-react";
import {
  AnimatePresence,
  motion,
  useDragControls,
  useReducedMotion,
  type PanInfo,
} from "motion/react";
import {
  useEffect,
  useId,
  useLayoutEffect,
  useRef,
  useState,
  type KeyboardEvent as ReactKeyboardEvent,
  type ReactNode,
} from "react";
import { createPortal } from "react-dom";

import { useMediaQuery } from "../lib/hooks/use-media-query";

const FOCUSABLE_SELECTOR
  = "a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex='-1'])";
const DISMISS_OFFSET_PX = 100;
const DISMISS_VELOCITY = 600;

interface ModalProps {
  isOpen: boolean;
  title: string;
  description?: string;
  headerExtra?: ReactNode;
  footer?: ReactNode;
  onClose: () => void;
  children: ReactNode;
}

export function Modal({
  isOpen,
  title,
  description,
  headerExtra,
  footer,
  onClose,
  children,
}: ModalProps) {
  const dialogRef = useRef<HTMLDivElement>(null);
  const openerRef = useRef<HTMLElement | null>(null);
  const [isMounted, setIsMounted] = useState(false);
  const titleId = useId();
  const isMobile = useMediaQuery("(max-width: 767px)");
  const shouldReduceMotion = useReducedMotion();
  const dragControls = useDragControls();
  const canDrag = isMobile && !shouldReduceMotion;

  useEffect(() => setIsMounted(true), []);

  useLayoutEffect(() => {
    if (!isOpen)
      return;

    openerRef.current = document.activeElement as HTMLElement | null;

    const previousOverflow = document.body.style.overflow;

    document.body.style.overflow = "hidden";
    dialogRef.current?.focus();

    return () => {
      document.body.style.overflow = previousOverflow;

      if (openerRef.current && document.contains(openerRef.current))
        openerRef.current.focus();
    };
  }, [isOpen, isMounted]);

  if (!isMounted)
    return null;

  function handleKeyDown(event: ReactKeyboardEvent<HTMLDivElement>) {
    if (event.key === "Escape") {
      event.stopPropagation();
      onClose();

      return;
    }

    if (event.key !== "Tab" || !dialogRef.current)
      return;

    const focusableElements = Array.from(
      dialogRef.current.querySelectorAll<HTMLElement>(FOCUSABLE_SELECTOR),
    );
    const firstElement = focusableElements[0];
    const lastElement = focusableElements[focusableElements.length - 1];

    if (!firstElement || !lastElement)
      return;

    if (event.shiftKey && document.activeElement === firstElement) {
      event.preventDefault();
      lastElement.focus();
    } else if (!event.shiftKey && document.activeElement === lastElement) {
      event.preventDefault();
      firstElement.focus();
    }
  }

  function handleDragEnd(_event: unknown, info: PanInfo) {
    if (info.offset.y > DISMISS_OFFSET_PX || info.velocity.y > DISMISS_VELOCITY)
      onClose();
  }

  const dialogMotion = shouldReduceMotion
    ? {
        initial: { opacity: 0 },
        animate: { opacity: 1 },
        exit: { opacity: 0 },
        transition: { duration: 0.15 },
      }
    : isMobile
      ? {
          initial: { y: "100%" },
          animate: { y: 0 },
          exit: { y: "100%" },
          transition: { type: "spring" as const, stiffness: 380, damping: 38 },
        }
      : {
          initial: { opacity: 0, y: 12 },
          animate: { opacity: 1, y: 0 },
          exit: { opacity: 0, y: 8 },
          transition: { duration: 0.18, ease: "easeOut" as const },
        };

  const dragProps = canDrag
    ? {
        drag: "y" as const,
        dragControls,
        dragListener: false,
        dragConstraints: { top: 0, bottom: 0 },
        dragElastic: { top: 0, bottom: 0.6 },
        onDragEnd: handleDragEnd,
      }
    : {};

  return createPortal(
    <AnimatePresence>
      {isOpen && (
        <div
          className="fixed inset-0 z-50 flex items-end justify-center md:items-center md:p-6"
          role="presentation"
        >
          <motion.button
            type="button"
            aria-label="Cerrar"
            tabIndex={-1}
            onClick={onClose}
            className="absolute inset-0 z-0 bg-slate-950/50 backdrop-blur-[2px]"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.15 }}
          />
          <motion.div
            ref={dialogRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby={titleId}
            tabIndex={-1}
            onKeyDown={handleKeyDown}
            className="relative z-10 flex max-h-[90vh] w-full flex-col overflow-hidden rounded-t-3xl border border-line/10 bg-surface shadow-raised outline-none md:max-h-[86vh] md:max-w-2xl md:rounded-3xl"
            {...dialogMotion}
            {...dragProps}
          >
            <div
              className="flex shrink-0 justify-center pb-1 pt-3 md:hidden"
              style={{ touchAction: "none" }}
              onPointerDown={(event) => {
                if (canDrag)
                  dragControls.start(event);
              }}
            >
              <span aria-hidden className="h-1.5 w-10 rounded-full bg-content-faint/30" />
            </div>
            <header
              className="flex shrink-0 items-start justify-between gap-4 border-b border-line/[0.08] px-5 py-4 md:px-6"
              style={canDrag ? { touchAction: "none" } : undefined}
              onPointerDown={(event) => {
                if (!canDrag || (event.target as HTMLElement).closest("button, a, input"))
                  return;

                dragControls.start(event);
              }}
            >
              <div className="flex min-w-0 flex-col gap-1">
                <h2 id={titleId} className="text-lg font-semibold tracking-tight text-content-strong">
                  {title}
                </h2>
                {description && <p className="text-sm text-content-muted">{description}</p>}
                {headerExtra}
              </div>
              <button
                type="button"
                onClick={onClose}
                aria-label="Cerrar"
                className="-mr-2 -mt-1 flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:h-9 md:w-9"
              >
                <X className="h-5 w-5" aria-hidden />
              </button>
            </header>
            <div className="min-h-0 flex-1 overflow-y-auto px-5 py-5 pb-[calc(1.25rem+env(safe-area-inset-bottom))] md:px-6">
              {children}
            </div>
            {footer && (
              <footer className="shrink-0 border-t border-line/[0.08] px-5 py-4 pb-[calc(1rem+env(safe-area-inset-bottom))] md:px-6">
                {footer}
              </footer>
            )}
          </motion.div>
        </div>
      )}
    </AnimatePresence>,
    document.body,
  );
}
