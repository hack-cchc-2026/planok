"use client";

import { ChevronLeft, ChevronRight } from "lucide-react";
import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from "react";

import { cn } from "../../lib/utils";
import {
  addDays,
  buildCalendarDays,
  formatLongDate,
  formatMonthLabel,
  parseIsoDate,
  shiftMonth,
  todayIso,
  type CalendarMonth,
} from "./calendar-dates";

const WEEKDAY_LABELS = ["L", "M", "M", "J", "V", "S", "D"];

const KEY_OFFSETS: Record<string, number> = {
  ArrowLeft: -1,
  ArrowRight: 1,
  ArrowUp: -7,
  ArrowDown: 7,
};

interface CalendarPanelProps {
  value: string;
  canClear: boolean;
  isLarge?: boolean;
  onSelect: (iso: string) => void;
  onClear: () => void;
}

function monthOf(iso: string): CalendarMonth {
  const parsed = parseIsoDate(iso) ?? parseIsoDate(todayIso());

  return { year: parsed?.year ?? 2026, monthIndex: parsed?.monthIndex ?? 0 };
}

export function CalendarPanel({ value, canClear, isLarge = false, onSelect, onClear }: CalendarPanelProps) {
  const today = todayIso();
  const [month, setMonth] = useState<CalendarMonth>(() => monthOf(value || today));
  const [focusedIso, setFocusedIso] = useState(value || today);
  const dayRefs = useRef(new Map<string, HTMLButtonElement>());
  const days = useMemo(() => buildCalendarDays(month), [month]);

  useEffect(() => {
    dayRefs.current.get(focusedIso)?.focus();
  }, [focusedIso, month]);

  function moveFocus(nextIso: string) {
    setFocusedIso(nextIso);
    setMonth(monthOf(nextIso));
  }

  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    const offset = KEY_OFFSETS[event.key];

    if (offset !== undefined) {
      event.preventDefault();
      moveFocus(addDays(focusedIso, offset));

      return;
    }

    if (event.key === "PageUp" || event.key === "PageDown") {
      event.preventDefault();

      const nextMonth = shiftMonth(month, event.key === "PageUp" ? -1 : 1);
      const day = parseIsoDate(focusedIso)?.day ?? 1;
      const lastDay = new Date(Date.UTC(nextMonth.year, nextMonth.monthIndex + 1, 0)).getUTCDate();

      moveFocus(new Date(Date.UTC(nextMonth.year, nextMonth.monthIndex, Math.min(day, lastDay))).toISOString().slice(0, 10));
    }
  }

  const navButtonClass = cn(
    "flex items-center justify-center rounded-lg text-content-muted outline-none transition-colors hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent",
    isLarge ? "h-11 w-11" : "h-9 w-9",
  );

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between gap-2">
        <button type="button" aria-label="Mes anterior" onClick={() => setMonth(shiftMonth(month, -1))} className={navButtonClass}>
          <ChevronLeft className="h-5 w-5" aria-hidden />
        </button>
        <p aria-live="polite" className="text-base font-semibold text-content-strong">{formatMonthLabel(month)}</p>
        <button type="button" aria-label="Mes siguiente" onClick={() => setMonth(shiftMonth(month, 1))} className={navButtonClass}>
          <ChevronRight className="h-5 w-5" aria-hidden />
        </button>
      </div>
      <div role="grid" aria-label={formatMonthLabel(month)} onKeyDown={handleKeyDown} className="flex flex-col gap-1">
        <div role="row" className="grid grid-cols-7">
          {WEEKDAY_LABELS.map((label, index) => (
            <span key={`${label}-${index}`} role="columnheader" className="flex h-8 items-center justify-center text-sm font-medium text-content-faint">
              {label}
            </span>
          ))}
        </div>
        <div role="row" className="grid grid-cols-7 gap-y-1">
          {days.map((day) => {
            const isSelected = day.iso === value;
            const isToday = day.iso === today;

            return (
              <span key={day.iso} role="gridcell" aria-selected={isSelected} className="flex justify-center">
                <button
                  ref={(element) => {
                    if (element)
                      dayRefs.current.set(day.iso, element);
                    else
                      dayRefs.current.delete(day.iso);
                  }}
                  type="button"
                  tabIndex={day.iso === focusedIso ? 0 : -1}
                  aria-label={formatLongDate(day.iso)}
                  aria-pressed={isSelected}
                  onClick={() => onSelect(day.iso)}
                  onFocus={() => setFocusedIso(day.iso)}
                  className={cn(
                    "tabular flex items-center justify-center rounded-full text-sm outline-none transition-colors focus-visible:ring-2 focus-visible:ring-accent/40",
                    isLarge ? "h-11 w-11 text-base" : "h-9 w-9",
                    isSelected && "bg-brand-500 font-semibold text-white shadow-button-brand hover:bg-brand-600",
                    !isSelected && day.isCurrentMonth && "text-content-strong hover:bg-brand-50 hover:text-brand-700",
                    !isSelected && !day.isCurrentMonth && "text-content-faint hover:bg-hover/[0.05]",
                    !isSelected && isToday && "font-semibold text-brand-700 ring-1 ring-inset ring-brand-500/40",
                  )}
                >
                  {day.day}
                </button>
              </span>
            );
          })}
        </div>
      </div>
      <div className="flex items-center justify-between gap-2 border-t border-line/[0.08] pt-3">
        {canClear
          ? (
              <button
                type="button"
                onClick={onClear}
                className={cn("rounded-lg px-2.5 text-sm font-medium text-content-muted outline-none hover:bg-hover/[0.05] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent", isLarge ? "min-h-11" : "min-h-9")}
              >
                Borrar
              </button>
            )
          : <span />}
        <button
          type="button"
          onClick={() => onSelect(today)}
          className={cn("rounded-lg px-2.5 text-sm font-semibold text-brand-700 outline-none hover:bg-brand-50 focus-visible:outline-2 focus-visible:outline-accent", isLarge ? "min-h-11" : "min-h-9")}
        >
          Hoy
        </button>
      </div>
    </div>
  );
}
