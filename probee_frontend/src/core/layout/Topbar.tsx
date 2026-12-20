"use client";

import { Bell, Search } from "lucide-react";
import { useRef, useState, type ReactNode } from "react";

import type { ProjectSummary } from "@/types";

import { BrandMark } from "@/shared/ui";

import { Breadcrumb } from "./Breadcrumb";
import type { Alert } from "./build-alerts";
import type { Crumb } from "./build-breadcrumb";
import { NotificationsSheet } from "./NotificationsSheet";
import { TopbarIndicators, type DataMode } from "./TopbarIndicators";
import type { NavItem } from "./nav-types";
import { UserMenu } from "./UserMenu";
import { UserMenuProjects } from "./UserMenuProjects";

interface TopbarProps {
  crumbs: readonly Crumb[];
  alerts: Alert[];
  menuItems: readonly NavItem[];
  activeHref: string | undefined;
  dataMode: DataMode;
  pendingReviewCount: number;
  today: string | null;
  hasCutoffDate: boolean;
  projectSelector: ReactNode;
  projects: readonly ProjectSummary[];
  selectedProjectId: string | null;
  onSelectProject: (projectId: string) => void;
  onCreateProject?: () => void;
  onSearchClick: () => void;
}

const ICON_BUTTON_CLASSES
  = "relative flex h-9 w-9 items-center justify-center rounded-lg text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.05] hover:text-content focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:hidden";

export function Topbar({
  crumbs,
  alerts,
  menuItems,
  activeHref,
  dataMode,
  pendingReviewCount,
  today,
  hasCutoffDate,
  projectSelector,
  projects,
  selectedProjectId,
  onSelectProject,
  onCreateProject,
  onSearchClick,
}: TopbarProps) {
  const pageLabel = crumbs[crumbs.length - 1]?.label ?? "Probee";

  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const notificationsTriggerRef = useRef<HTMLButtonElement>(null);

  return (
    <header className="sticky top-0 z-20 border-b border-line/[0.08] bg-panel/80 pt-[env(safe-area-inset-top)] backdrop-blur-md print:hidden">
      <div className="h-px w-full bg-gradient-to-r from-transparent via-accent/30 to-transparent" />

      <div className="flex min-h-[56px] items-center justify-between gap-2 px-4 py-2 md:gap-3 md:px-6">
        <div className="flex min-w-0 items-center gap-2 md:gap-3">
          <div className="flex items-center gap-1.5 md:hidden">
            <BrandMark showName={false} className="[&_svg]:h-8 [&_svg]:w-8" />
          </div>

          <span className="truncate text-lg font-semibold text-content-strong md:hidden">{pageLabel}</span>
          <div className="hidden min-w-0 md:block">{projectSelector}</div>

          <div className="hidden min-w-0 md:block">
            <Breadcrumb crumbs={crumbs} />
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2 md:gap-3">
          <button
            ref={notificationsTriggerRef}
            type="button"
            aria-label="Notificaciones"
            title="Notificaciones"
            aria-haspopup="dialog"
            aria-expanded={isNotificationsOpen}
            onClick={() => setIsNotificationsOpen(true)}
            className={ICON_BUTTON_CLASSES}
          >
            <Bell className="h-5 w-5" aria-hidden />

            {alerts.length > 0 && (
              <span aria-hidden className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-accent ring-2 ring-panel" />
            )}
          </button>

          <button
            type="button"
            aria-label="Buscar"
            title="Buscar"
            onClick={onSearchClick}
            className={ICON_BUTTON_CLASSES}
          >
            <Search className="h-5 w-5" aria-hidden />
          </button>

          <div className="hidden md:flex">
            <TopbarIndicators
              dataMode={dataMode}
              pendingReviewCount={pendingReviewCount}
              today={today}
              hasCutoffDate={hasCutoffDate}
            />
          </div>

          <div className="flex items-center md:hidden">
            <UserMenu
              variant="compact"
              links={menuItems}
              activeHref={activeHref}
              renderSection={(close) => (
                <UserMenuProjects
                  projects={projects}
                  selectedProjectId={selectedProjectId}
                  onSelect={onSelectProject}
                  onCreate={onCreateProject}
                  onDone={close}
                />
              )}
            />
          </div>
        </div>
      </div>

      <NotificationsSheet
        isOpen={isNotificationsOpen}
        alerts={alerts}
        onClose={() => setIsNotificationsOpen(false)}
        returnFocusRef={notificationsTriggerRef}
      />
    </header>
  );
}
