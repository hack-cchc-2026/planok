import type { ReactNode } from "react";

import { cn } from "../lib/utils";
import { SearchIcon, SidebarToggleIcon } from "./icons";

interface SecondarySidebarPanelProps {
  label: string;
  title: string;
  collapseLabel: string;
  searchValue: string;
  searchPlaceholder: string;
  isEmbedded?: boolean;
  onSearchChange: (value: string) => void;
  onCollapse: () => void;
  children: ReactNode;
}

export function SecondarySidebarPanel({
  label,
  title,
  collapseLabel,
  searchValue,
  searchPlaceholder,
  isEmbedded = false,
  onSearchChange,
  onCollapse,
  children,
}: SecondarySidebarPanelProps) {
  return (
    <aside
      aria-label={label}
      className={cn(
        "flex flex-col gap-4",
        isEmbedded
          ? "w-full"
          : "h-full w-[21rem] shrink-0 border-r border-line/[0.08] bg-panel/80 px-3 backdrop-blur-sm",
      )}
    >
      <div className={cn("min-h-[57px] items-center gap-2.5 pb-2 pl-1 pt-3", isEmbedded ? "hidden" : "flex")}>
        <span className="flex-1 truncate text-base font-bold tracking-tight text-content-strong">
          {title}
        </span>
        <button
          type="button"
          onClick={onCollapse}
          aria-label={collapseLabel}
          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.05] hover:text-content focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:h-9 md:w-9"
        >
          <SidebarToggleIcon className="h-5 w-5" />
        </button>
      </div>
      <div className="relative">
        <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-content-faint" />
        <input
          type="search"
          value={searchValue}
          onChange={(event) => onSearchChange(event.target.value)}
          placeholder={searchPlaceholder}
          aria-label={searchPlaceholder.replace("…", "")}
          className="h-11 w-full rounded-xl border border-line/15 bg-elevated pl-10 pr-3 text-base text-content-strong shadow-sm outline-none transition placeholder:text-content-faint focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm"
        />
      </div>
      {children}
    </aside>
  );
}
