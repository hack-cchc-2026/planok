import { LogOut, PanelLeftClose, PanelLeftOpen } from "lucide-react";

import { ROLE_LABELS } from "@/shared/lib/constants";
import { cn } from "@/shared/lib/utils";
import { Avatar, BrandMark } from "@/shared/ui";
import type { Actor } from "@/types";

import { NavItemLink } from "./NavItemLink";
import type { NavigationItem } from "./navigation-items";

interface SidebarProps {
  items: NavigationItem[];
  activeHref: string;
  actor: Actor;
  isCollapsed: boolean;
  onToggleCollapsed: () => void;
  onSignOut: () => void;
}

export function Sidebar({
  items,
  activeHref,
  actor,
  isCollapsed,
  onToggleCollapsed,
  onSignOut,
}: SidebarProps) {
  const ToggleIcon = isCollapsed ? PanelLeftOpen : PanelLeftClose;

  return (
    <aside
      className={cn(
        "dark sticky top-0 hidden h-screen shrink-0 flex-col gap-6 border-r border-line/[0.08] bg-space-canvas px-3 py-4 text-content transition-[width] duration-200 md:flex",
        isCollapsed ? "w-[68px]" : "w-64",
      )}
    >
      <div className={cn("flex items-center", isCollapsed ? "justify-center" : "justify-between px-1")}>
        {isCollapsed
          ? <BrandMark showName={false} />
          : <BrandMark className="[&_span]:text-frost-50" />}

        {!isCollapsed && (
          <button
            type="button"
            onClick={onToggleCollapsed}
            aria-label="Contraer menú"
            className="flex h-9 w-9 items-center justify-center rounded-lg text-content-muted hover:bg-hover/[0.06] hover:text-content"
          >
            <ToggleIcon className="h-5 w-5" aria-hidden />
          </button>
        )}
      </div>

      {isCollapsed && (
        <button
          type="button"
          onClick={onToggleCollapsed}
          aria-label="Expandir menú"
          className="mx-auto flex h-9 w-9 items-center justify-center rounded-lg text-content-muted hover:bg-hover/[0.06] hover:text-content"
        >
          <ToggleIcon className="h-5 w-5" aria-hidden />
        </button>
      )}

      <nav aria-label="Principal" className="flex flex-col gap-1">
        {!isCollapsed && (
          <p className="px-3 pb-1.5 text-[0.6875rem] font-semibold uppercase tracking-[0.08em] text-content-faint">
            Menú
          </p>
        )}

        {items.map((item) => (
          <NavItemLink
            key={item.href}
            item={item}
            isActive={item.href === activeHref}
            layout={isCollapsed ? "rail" : "sidebar"}
          />
        ))}
      </nav>

      <div className="mt-auto flex flex-col gap-3">
        <div className="h-px bg-line/[0.08]" />

        <div className={cn("flex items-center gap-3", isCollapsed && "justify-center")}>
          <Avatar name={actor.name} />

          {!isCollapsed && (
            <div className="flex min-w-0 flex-1 flex-col">
              <p className="truncate text-sm font-semibold text-content-strong">{actor.name}</p>
              <p className="truncate text-xs text-content-muted">{ROLE_LABELS[actor.role]}</p>
            </div>
          )}

          {!isCollapsed && (
            <button
              type="button"
              onClick={onSignOut}
              aria-label="Cambiar rol"
              title="Cambiar rol"
              className="flex h-9 w-9 items-center justify-center rounded-lg text-content-muted hover:bg-hover/[0.06] hover:text-content"
            >
              <LogOut className="h-[18px] w-[18px]" aria-hidden />
            </button>
          )}
        </div>

        {isCollapsed && (
          <button
            type="button"
            onClick={onSignOut}
            aria-label="Cambiar rol"
            className="mx-auto flex h-9 w-9 items-center justify-center rounded-lg text-content-muted hover:bg-hover/[0.06] hover:text-content"
          >
            <LogOut className="h-[18px] w-[18px]" aria-hidden />
          </button>
        )}
      </div>
    </aside>
  );
}
