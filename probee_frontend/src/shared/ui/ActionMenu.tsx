"use client";

import { MoreVertical, type LucideIcon } from "lucide-react";
import { useEffect, useRef } from "react";

import { usePopover } from "../lib/hooks";
import { cn } from "../lib/utils";

export interface ActionMenuItem {
  key: string;
  label: string;
  icon: LucideIcon;
  tone?: "default" | "danger";
  onSelect: () => void;
}

interface ActionMenuProps {
  label: string;
  items: ActionMenuItem[];
  triggerClassName?: string;
}

export function ActionMenu({ label, items, triggerClassName }: ActionMenuProps) {
  const { isOpen, toggle, close, containerRef, triggerRef, popoverId } = usePopover();
  const firstItemRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (isOpen)
      firstItemRef.current?.focus();
  }, [isOpen]);

  if (items.length === 0)
    return null;

  return (
    <div ref={containerRef} className="relative">
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="menu"
        aria-expanded={isOpen}
        aria-controls={isOpen ? popoverId : undefined}
        aria-label={label}
        onClick={toggle}
        className={cn(
          "flex h-11 w-11 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
          triggerClassName,
        )}
      >
        <MoreVertical className="h-[18px] w-[18px]" aria-hidden />
      </button>
      {isOpen && (
        <div
          id={popoverId}
          role="menu"
          aria-label={label}
          className="absolute right-0 top-[calc(100%+0.5rem)] z-50 w-60 rounded-xl border border-line/10 bg-elevated p-1.5 shadow-menu"
        >
          {items.map((item, index) => {
            const Icon = item.icon;

            return (
              <div key={item.key}>
                {item.tone === "danger" && index > 0 && <div aria-hidden className="mx-1 my-1 h-px bg-line/10" />}
                <button
                  ref={index === 0 ? firstItemRef : undefined}
                  type="button"
                  role="menuitem"
                  onClick={() => {
                    close();
                    item.onSelect();
                  }}
                  className={cn(
                    "flex min-h-11 w-full items-center gap-2.5 rounded-lg px-2.5 text-left text-base font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:min-h-10 md:text-sm",
                    item.tone === "danger" ? "text-red-700 hover:bg-red-50" : "text-content hover:bg-hover/[0.06] hover:text-content-strong",
                  )}
                >
                  <Icon className="h-[18px] w-[18px] shrink-0" aria-hidden />
                  {item.label}
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
