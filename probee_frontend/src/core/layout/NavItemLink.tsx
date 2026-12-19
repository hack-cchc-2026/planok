import Link from "next/link";

import { cn } from "@/shared/lib/utils";

import type { NavigationItem } from "./navigation-items";

interface NavItemLinkProps {
  item: NavigationItem;
  isActive: boolean;
  layout: "sidebar" | "rail" | "bottom";
}

const LAYOUT_CLASSES = {
  sidebar: "min-h-11 gap-3 rounded-xl px-3 text-sm font-medium",
  rail: "h-11 w-11 justify-center rounded-xl",
  bottom:
    "min-h-14 flex-1 flex-col justify-center gap-1 rounded-lg px-1 text-[0.8125rem] font-medium",
} as const;

export function NavItemLink({ item, isActive, layout }: NavItemLinkProps) {
  const Icon = item.icon;
  const baseClasses
    = "group relative flex items-center outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

  const activeClasses = layout === "bottom"
    ? "text-accent"
    : "bg-accent/15 text-accent shadow-[inset_0_1px_0_0_rgb(var(--line)/0.08)]";

  const stateClasses = isActive
    ? activeClasses
    : "text-content-muted hover:bg-hover/[0.05] hover:text-content";

  if (!item.isAvailable) {
    return (
      <span
        aria-disabled="true"
        title="Disponible próximamente"
        className={cn(baseClasses, LAYOUT_CLASSES[layout], "cursor-not-allowed text-content-faint/70")}
      >
        <Icon className={cn("shrink-0", layout === "bottom" ? "h-[22px] w-[22px]" : "h-5 w-5")} aria-hidden />

        {layout === "rail"
          ? <span className="sr-only">{item.label}</span>
          : <span className="truncate">{item.label}</span>}

        {layout === "sidebar" && (
          <span className="ml-auto rounded-md bg-hover/[0.07] px-1.5 py-0.5 text-[0.6875rem] font-medium text-content-faint">
            Pronto
          </span>
        )}
      </span>
    );
  }

  return (
    <Link
      href={item.href}
      aria-current={isActive ? "page" : undefined}
      className={cn(baseClasses, LAYOUT_CLASSES[layout], stateClasses)}
    >
      {isActive && layout !== "bottom" && (
        <span
          aria-hidden
          className="absolute -left-3 top-1/2 h-5 w-1 -translate-y-1/2 rounded-full bg-accent"
        />
      )}

      <Icon className={cn("shrink-0", layout === "bottom" ? "h-[22px] w-[22px]" : "h-5 w-5")} aria-hidden />

      {layout === "rail"
        ? <span className="sr-only">{item.label}</span>
        : <span className={cn(layout === "bottom" ? "leading-none" : "truncate")}>{item.label}</span>}
    </Link>
  );
}
