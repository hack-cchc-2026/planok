import { Bell, CircleHelp, Search } from "lucide-react";

import { BrandMark } from "@/shared/ui";
import { SidebarToggleIcon } from "@/shared/ui/icons";
import { cn } from "@/shared/lib/utils";

import { AlertsPanel } from "./AlertsPanel";
import type { Alert } from "./build-alerts";
import { FullWidthDivider } from "./FullWidthDivider";
import { HelpMenu } from "./HelpMenu";
import type { NavItem } from "./nav-types";
import { NavItemLink } from "./NavItemLink";
import { SectionLabel } from "./SectionLabel";
import { SidebarFlyoutMenu } from "./SidebarFlyoutMenu";
import { UserMenu } from "./UserMenu";
import { UtilityButton } from "./UtilityButton";

interface SidebarProps {
  items: readonly NavItem[];
  activeIndex: number;
  accountItems: readonly NavItem[];
  activeHref: string | undefined;
  brandTitle: string;
  collapsed: boolean;
  alerts: Alert[];
  onToggleCollapsed: () => void;
  onSearchClick: () => void;
}

const TOGGLE_BUTTON_CLASSES
  = "flex shrink-0 items-center justify-center rounded-lg text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.05] hover:text-content focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export function Sidebar({
  items,
  activeIndex,
  accountItems,
  activeHref,
  brandTitle,
  collapsed,
  alerts,
  onToggleCollapsed,
  onSearchClick,
}: SidebarProps) {
  return (
    <aside
      className={cn(
        "sticky top-0 z-30 hidden h-full shrink-0 flex-col border-r border-line/[0.08] bg-panel/80 backdrop-blur-sm transition-[width] duration-200 md:flex print:hidden",
        collapsed ? "w-[4.5rem] px-2" : "w-64 px-3",
      )}
    >
      <div className={cn("flex min-h-[57px] items-center gap-2 py-3", collapsed && "justify-center")}>
        <BrandMark showName={false} />

        {!collapsed && (
          <>
            <div className="flex min-w-0 flex-1 items-center gap-2">
              <span className="truncate text-sm font-bold tracking-tight text-content-strong">
                {brandTitle}
              </span>
            </div>

            <button
              type="button"
              onClick={onToggleCollapsed}
              aria-label="Colapsar menú"
              className={cn(TOGGLE_BUTTON_CLASSES, "h-8 w-8")}
            >
              <SidebarToggleIcon className="h-5 w-5" />
            </button>
          </>
        )}
      </div>

      {collapsed && (
        <div className="flex justify-center pb-2">
          <button
            type="button"
            onClick={onToggleCollapsed}
            aria-label="Expandir menú"
            className={cn(TOGGLE_BUTTON_CLASSES, "h-9 w-9")}
          >
            <SidebarToggleIcon className="h-5 w-5" />
          </button>
        </div>
      )}

      <FullWidthDivider collapsed={collapsed} />

      <div className={cn("flex flex-col gap-1 py-3", collapsed && "items-center")}>
        <UtilityButton
          icon={Search}
          label="Buscar"
          hint="⌘K"
          collapsed={collapsed}
          onClick={onSearchClick}
        />

        <SidebarFlyoutMenu
          icon={Bell}
          label="Notificaciones"
          collapsed={collapsed}
          align="top"
          hideChevron
          badgeCount={alerts.length}
        >
          <AlertsPanel alerts={alerts} />
        </SidebarFlyoutMenu>
      </div>

      <FullWidthDivider collapsed={collapsed} />

      <nav
        aria-label="Navegación principal"
        className={cn("flex flex-1 flex-col gap-1 py-3", collapsed && "items-center")}
      >
        {!collapsed && <SectionLabel>Menú</SectionLabel>}

        {items.map((item, index) => (
          <NavItemLink
            key={item.label}
            item={item}
            isActive={index === activeIndex}
            layout={collapsed ? "sidebar-rail" : "sidebar-expanded"}
          />
        ))}
      </nav>

      <FullWidthDivider collapsed={collapsed} />

      <div className={cn("flex flex-col gap-1 py-3", collapsed && "items-center")}>
        {!collapsed && <SectionLabel>Otros</SectionLabel>}

        <SidebarFlyoutMenu icon={CircleHelp} label="Ayuda" collapsed={collapsed}>
          <HelpMenu />
        </SidebarFlyoutMenu>
      </div>

      <FullWidthDivider collapsed={collapsed} />

      <div className={cn("flex flex-col py-3", collapsed && "items-center")}>
        <UserMenu variant="footer" collapsed={collapsed} links={accountItems} activeHref={activeHref} />
      </div>
    </aside>
  );
}
