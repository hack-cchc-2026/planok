"use client";

import { usePathname } from "next/navigation";
import { useCallback, useState, type ReactNode } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import { useSession } from "@/shared/lib/session";

import { BottomNav } from "./BottomNav";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";
import { NAVIGATION_ITEMS } from "./navigation-items";
import { resolvePageTitle } from "./resolve-page-title";

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const pathname = usePathname();
  const dataSource = useDataSource();
  const { actor, signOut } = useSession();
  const [isCollapsed, setIsCollapsed] = useState(false);

  const loadOverview = useCallback(() => dataSource.getProjectOverview(), [dataSource]);
  const { data: overview } = useAsyncData(loadOverview, actor !== null);

  if (!actor)
    return null;

  const navigationItems = NAVIGATION_ITEMS[actor.role];
  const simulatedToday = overview?.project.simulatedToday ?? null;

  return (
    <div className="flex min-h-screen bg-canvas bg-workspace-canvas">
      <Sidebar
        items={navigationItems}
        activeHref={pathname}
        actor={actor}
        isCollapsed={isCollapsed}
        onToggleCollapsed={() => setIsCollapsed((current) => !current)}
        onSignOut={signOut}
      />

      <div className="flex min-w-0 flex-1 flex-col pb-20 md:pb-0">
        <Topbar
          title={resolvePageTitle(pathname)}
          actor={actor}
          simulatedToday={simulatedToday}
          onSignOut={signOut}
        />

        <main className="flex-1">{children}</main>
      </div>

      <BottomNav items={navigationItems} activeHref={pathname} />
    </div>
  );
}
