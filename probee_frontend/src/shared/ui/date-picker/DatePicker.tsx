"use client";

import { CalendarDays } from "lucide-react";
import { useCallback, useEffect, useLayoutEffect, useRef, useState, type CSSProperties } from "react";
import { createPortal } from "react-dom";

import { useMediaQuery } from "../../lib/hooks/use-media-query";
import { cn } from "../../lib/utils";
import { Modal } from "../Modal";
import { formatDisplayDate } from "./calendar-dates";
import { CalendarPanel } from "./CalendarPanel";

const PANEL_WIDTH_PX = 304;
const PANEL_HEIGHT_PX = 380;
const VIEWPORT_MARGIN_PX = 8;

interface DatePickerProps {
  id?: string;
  label: string;
  value: string;
  required?: boolean;
  placeholder?: string;
  className?: string;
  onChange: (iso: string) => void;
}

export function DatePicker({
  id,
  label,
  value,
  required = false,
  placeholder = "Elegir fecha",
  className,
  onChange,
}: DatePickerProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [panelStyle, setPanelStyle] = useState<CSSProperties>({});
  const triggerRef = useRef<HTMLButtonElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const isMobile = useMediaQuery("(max-width: 767px)");
  const displayValue = formatDisplayDate(value);

  const close = useCallback(() => {
    setIsOpen(false);
    triggerRef.current?.focus();
  }, []);

  const placePanel = useCallback(() => {
    const rect = triggerRef.current?.getBoundingClientRect();

    if (!rect)
      return;

    const fitsBelow = rect.bottom + PANEL_HEIGHT_PX + VIEWPORT_MARGIN_PX < window.innerHeight;
    const left = Math.max(VIEWPORT_MARGIN_PX, Math.min(rect.left, window.innerWidth - PANEL_WIDTH_PX - VIEWPORT_MARGIN_PX));

    setPanelStyle(fitsBelow
      ? { top: rect.bottom + 6, left }
      : { bottom: window.innerHeight - rect.top + 6, left });
  }, []);

  useLayoutEffect(() => {
    if (isOpen && !isMobile)
      placePanel();
  }, [isOpen, isMobile, placePanel]);

  useEffect(() => {
    if (!isOpen || isMobile)
      return;

    function handlePointerDown(event: MouseEvent) {
      const target = event.target as Node;

      if (!panelRef.current?.contains(target) && !triggerRef.current?.contains(target))
        setIsOpen(false);
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape")
        close();
    }

    document.addEventListener("mousedown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);
    window.addEventListener("resize", placePanel);
    window.addEventListener("scroll", placePanel, true);

    return () => {
      document.removeEventListener("mousedown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("resize", placePanel);
      window.removeEventListener("scroll", placePanel, true);
    };
  }, [isOpen, isMobile, close, placePanel]);

  function select(iso: string) {
    onChange(iso);
    close();
  }

  const panel = (
    <CalendarPanel
      value={value}
      canClear={!required && value !== ""}
      isLarge={isMobile}
      onSelect={select}
      onClear={() => select("")}
    />
  );

  return (
    <div className="relative min-w-0">
      <input
        id={id}
        type="date"
        aria-label={label}
        aria-hidden
        tabIndex={-1}
        required={required}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="sr-only"
      />
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="dialog"
        aria-expanded={isOpen}
        aria-label={`${label}: ${displayValue || "sin fecha"}`}
        onClick={() => setIsOpen((current) => !current)}
        className={cn("flex items-center gap-2 text-left", className, isOpen && "border-accent/70 ring-[3px] ring-accent/15")}
      >
        <span className={cn("tabular min-w-0 flex-1 truncate", !displayValue && "text-content-faint")}>
          {displayValue || placeholder}
        </span>
        <CalendarDays className="h-4 w-4 shrink-0 text-content-faint" aria-hidden />
      </button>
      {isMobile
        ? (
            <Modal isOpen={isOpen} title={label} description={displayValue || undefined} onClose={() => setIsOpen(false)}>
              {panel}
            </Modal>
          )
        : isOpen && createPortal(
          <div
            ref={panelRef}
            role="dialog"
            aria-label={label}
            style={{ ...panelStyle, width: PANEL_WIDTH_PX }}
            className="fixed z-[70] rounded-2xl border border-line/10 bg-elevated p-3 shadow-menu motion-safe:animate-rise-in"
          >
            {panel}
          </div>,
          document.body,
        )}
    </div>
  );
}
