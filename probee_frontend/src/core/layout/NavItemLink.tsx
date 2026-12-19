import Link from "next/link";

import { cn } from "@/shared/lib/utils";

import type { NavItem } from "./nav-types";

interface NavItemLinkProps {
  item: NavItem;
  isActive: boolean;
  layout: "sidebar-expanded" | "sidebar-rail" | "bottom";
}

const BASE_CLASSES
  = "group relative flex items-center outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

const LAYOUT_CLASSES = {
  "sidebar-expanded": "min-h-[44px] gap-3 rounded-xl px-3 py-2.5 text-sm font-medium",
  "sidebar-rail": "min-h-[44px] w-11 justify-center rounded-xl text-sm font-medium",
  bottom:
    "min-h-[44px] min-w-[44px] flex-1 flex-col items-center justify-center gap-1 rounded-lg px-1 py-1.5 text-center text-[0.6875rem] font-medium",
} as const;

export function NavItemLink({ item, isActive, layout }: NavItemLinkProps) {
  const Icon = item.icon;
  const iconClasses = cn("shrink-0", layout === "bottom" ? "h-[22px] w-[22px]" : "h-5 w-5");

  const labelNode = layout === "sidebar-rail"
    ? <span className="sr-only">{item.label}</span>
    : <span className={cn(layout === "bottom" ? "leading-none" : "truncate")}>{item.label}</span>;

  if (!item.isAvailable) {
    return (
      <span
        aria-disabled="true"
        title={`${item.label}: disponible próximamente`}
        className={cn(BASE_CLASSES, LAYOUT_CLASSES[layout], "cursor-not-allowed text-content-faint/70")}
      >
        <Icon className={iconClasses} aria-hidden />
        {labelNode}

        {layout === "sidebar-expanded" && (
          <span className="ml-auto rounded-md bg-hover/[0.07] px-1.5 py-0.5 text-[0.6875rem] font-medium text-content-faint">
            Pronto
          </span>
        )}
      </span>
    );
  }

  const activeClasses = layout === "bottom"
    ? "text-accent"
    : "bg-accent/15 text-accent shadow-[inset_0_1px_0_0_rgb(var(--line)/0.08)]";

  const stateClasses = isActive
    ? activeClasses
    : "text-content-muted hover:bg-hover/[0.05] hover:text-content";

  return (
    <Link
      href={item.href}
      aria-current={isActive ? "page" : undefined}
      className={cn(BASE_CLASSES, LAYOUT_CLASSES[layout], stateClasses)}
    >
      {isActive && layout !== "bottom" && (
        <span
          aria-hidden
          className={cn(
            "absolute left-0 top-1/2 h-5 w-0.5 -translate-y-1/2 rounded-full bg-accent",
            layout === "sidebar-rail" ? "-left-1.5" : "-left-2",
          )}
        />
      )}

      <Icon className={iconClasses} aria-hidden />
      {labelNode}
    </Link>
  );
}
