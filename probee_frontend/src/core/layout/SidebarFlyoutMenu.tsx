"use client";

import { ChevronRight, type LucideIcon } from "lucide-react";
import { useEffect, useId, useRef, useState, type ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

interface SidebarFlyoutMenuProps {
  icon: LucideIcon;
  label: string;
  children: ReactNode;
  collapsed: boolean;
  align?: "top" | "bottom";
  hideChevron?: boolean;
  badgeCount?: number;
}

export function SidebarFlyoutMenu({
  icon: Icon,
  label,
  children,
  collapsed,
  align = "bottom",
  hideChevron = false,
  badgeCount = 0,
}: SidebarFlyoutMenuProps) {
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const menuId = useId();

  useEffect(() => {
    if (!isOpen)
      return;

    function handlePointerDown(event: MouseEvent) {
      if (!containerRef.current?.contains(event.target as Node))
        setIsOpen(false);
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
        triggerRef.current?.focus();
      }
    }

    document.addEventListener("mousedown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("mousedown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  return (
    <div ref={containerRef} className="relative">
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="menu"
        aria-expanded={isOpen}
        aria-controls={isOpen ? menuId : undefined}
        aria-label={collapsed ? label : undefined}
        title={collapsed ? label : undefined}
        onClick={() => setIsOpen((current) => !current)}
        className={cn(
          "group flex min-h-[44px] items-center rounded-xl text-sm font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
          isOpen
            ? "bg-hover/[0.06] text-content-strong"
            : "text-content-muted hover:bg-hover/[0.05] hover:text-content",
          collapsed ? "w-11 justify-center" : "w-full gap-3 px-3",
        )}
      >
        <span className="relative shrink-0">
          <Icon className="h-5 w-5" aria-hidden />

          {badgeCount > 0 && (
            <span
              aria-hidden
              className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-accent ring-2 ring-panel"
            />
          )}
        </span>

        {collapsed
          ? <span className="sr-only">{label}</span>
          : (
              <>
                <span className="flex-1 truncate text-left">{label}</span>

                {badgeCount > 0 && (
                  <span className="tabular rounded-full bg-accent/20 px-1.5 py-0.5 text-[0.6875rem] font-semibold text-accent">
                    {badgeCount}
                  </span>
                )}

                {!hideChevron && (
                  <ChevronRight className="h-4 w-4 shrink-0 text-content-faint transition-colors group-hover:text-content-muted" aria-hidden />
                )}
              </>
            )}
      </button>

      {isOpen && (
        <div
          id={menuId}
          role="menu"
          aria-label={label}
          onClick={() => setIsOpen(false)}
          className={cn(
            "absolute left-[calc(100%+0.5rem)] z-40 w-72 overflow-hidden rounded-2xl border border-line/10 bg-elevated p-1.5 shadow-menu motion-safe:animate-rise-in",
            align === "bottom" ? "bottom-0" : "top-0",
          )}
        >
          {children}
        </div>
      )}
    </div>
  );
}
