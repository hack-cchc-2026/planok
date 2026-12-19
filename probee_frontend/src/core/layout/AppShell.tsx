"use client";

import { usePathname } from "next/navigation";
import { useEffect, useMemo, useState, type ReactNode } from "react";

import { SecondarySidebarSlot } from "@/shared/lib/layout";
import { useSession } from "@/shared/lib/session";

import { BottomNav } from "./BottomNav";
import { buildAlerts } from "./build-alerts";
import { buildBreadcrumb } from "./build-breadcrumb";
import { buildCommands } from "./build-commands";
import { CommandPalette } from "./CommandPalette";
import { buildNavigationItems } from "./build-navigation-items";
import { NavigationProgress } from "./NavigationProgress";
import { resolveActiveNav } from "./resolve-active-nav";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";
import { useShellData } from "./use-shell-data";

const DATA_MODE = process.env.NEXT_PUBLIC_DATA_SOURCE === "memory" ? "demo" : "live";

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const pathname = usePathname();
  const { user } = useSession();
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [isPaletteOpen, setIsPaletteOpen] = useState(false);
  const { data } = useShellData(user !== null);

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setIsPaletteOpen((current) => !current);
      }
    }

    document.addEventListener("keydown", handleKeyDown);

    return () => document.removeEventListener("keydown", handleKeyDown);
  }, []);

  const navigationItems = useMemo(() => buildNavigationItems(user?.permissions), [user]);
  const activeIndex = resolveActiveNav(navigationItems, pathname);

  const alerts = useMemo(
    () => (data ? buildAlerts(data.evidences, data.overview.workItems) : []),
    [data],
  );

  const commands = useMemo(
    () => buildCommands(navigationItems, data?.overview.workItems ?? [], data?.overview.zones ?? []),
    [navigationItems, data],
  );

  if (!user)
    return null;

  const crumbs = buildBreadcrumb(navigationItems, activeIndex, data?.overview.project.name ?? user.tenant.name);
  const pendingReviewCount = data?.evidences.filter((evidence) => evidence.status === "pendiente").length ?? 0;

  return (
    <div className="fixed inset-0 flex overflow-hidden bg-canvas bg-workspace-canvas text-content print:static print:block print:overflow-visible print:bg-white">
      <NavigationProgress />

      <Sidebar
        items={navigationItems}
        activeIndex={activeIndex}
        brandTitle="Probee"
        collapsed={isCollapsed}
        alerts={alerts}
        onToggleCollapsed={() => setIsCollapsed((current) => !current)}
        onSearchClick={() => setIsPaletteOpen(true)}
      />

      <div className="flex min-w-0 flex-1 flex-col overflow-hidden print:block print:overflow-visible">
        <Topbar
          crumbs={crumbs}
          alerts={alerts}
          dataMode={DATA_MODE}
          pendingReviewCount={pendingReviewCount}
          simulatedToday={data?.overview.project.simulatedToday ?? null}
          onSearchClick={() => setIsPaletteOpen(true)}
        />

        <div className="flex min-h-0 flex-1 print:block">
          <SecondarySidebarSlot />

          <main className="flex min-h-0 min-w-0 flex-1 flex-col overflow-y-auto overflow-x-hidden pb-[calc(5rem+env(safe-area-inset-bottom))] print:block print:overflow-visible print:pb-0 md:pb-0">
            {children}
          </main>
        </div>
      </div>

      <BottomNav items={navigationItems} activeIndex={activeIndex} />

      <CommandPalette
        isOpen={isPaletteOpen}
        commands={commands}
        onClose={() => setIsPaletteOpen(false)}
      />
    </div>
  );
}
