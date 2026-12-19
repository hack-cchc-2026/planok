"use client";

import type { ReactNode } from "react";
import { usePopover } from "@/shared/lib/hooks";
import { cn } from "@/shared/lib/utils";

interface PopoverOption<TValue extends string> {
  value: TValue;
  label: string;
}

interface OptionPopoverProps<TValue extends string> {
  icon: ReactNode;
  triggerLabel: string;
  dialogLabel: string;
  options: ReadonlyArray<PopoverOption<TValue>>;
  selectedValue: TValue;
  isActive?: boolean;
  onChange: (value: TValue) => void;
}

export function OptionPopover<TValue extends string>({
  icon,
  triggerLabel,
  dialogLabel,
  options,
  selectedValue,
  isActive = false,
  onChange,
}: OptionPopoverProps<TValue>) {
  const { isOpen, toggle, close, containerRef, triggerRef, popoverId } = usePopover();

  return (
    <div ref={containerRef} className="relative">
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="dialog"
        aria-expanded={isOpen}
        aria-controls={isOpen ? popoverId : undefined}
        aria-label={triggerLabel}
        onClick={toggle}
        className="relative flex h-11 w-11 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
      >
        {icon}
        {isActive && (
          <span aria-hidden className="absolute right-2 top-2 h-2 w-2 rounded-full bg-accent ring-2 ring-elevated" />
        )}
      </button>
      {isOpen && (
        <div
          id={popoverId}
          role="dialog"
          aria-label={dialogLabel}
          className="absolute right-0 top-[calc(100%+0.5rem)] z-50 w-60 rounded-xl border border-line/10 bg-elevated p-1.5 shadow-menu"
        >
          <div role="radiogroup" aria-label={dialogLabel}>
            {options.map((option) => {
              const isSelected = option.value === selectedValue;

              return (
                <button
                  key={option.value}
                  type="button"
                  role="radio"
                  aria-checked={isSelected}
                  onClick={() => {
                    onChange(option.value);
                    close();
                  }}
                  className={cn(
                    "flex min-h-11 w-full items-center justify-between gap-2 rounded-lg px-2.5 text-base font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:text-sm",
                    isSelected
                      ? "bg-accent/15 text-accent"
                      : "text-content hover:bg-hover/[0.06] hover:text-content-strong",
                  )}
                >
                  {option.label}
                  {isSelected && <span aria-hidden className="h-1.5 w-1.5 rounded-full bg-accent" />}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
