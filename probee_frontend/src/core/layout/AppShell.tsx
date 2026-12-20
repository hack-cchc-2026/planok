"use client";

import { usePathname } from "next/navigation";
import { useEffect, useMemo, useState, type ReactNode } from "react";

import { SecondarySidebarSlot } from "@/shared/lib/layout";
import { hasPermission } from "@/shared/lib/permissions";
import { ProjectSelectionProvider, useProjectSelection } from "@/shared/lib/project-selection";
import { useSession } from "@/shared/lib/session";
import { ErrorState, PageSkeleton } from "@/shared/ui";
import { ProjectFormModal } from "@/shared/ui/project";

import { BottomNav } from "./BottomNav";
import { splitAccountNavItems } from "./split-account-nav-items";
import { splitBottomNavItems } from "./split-bottom-nav-items";
import { buildAlerts } from "./build-alerts";
import { buildBreadcrumb } from "./build-breadcrumb";
import { buildCommands } from "./build-commands";
import { CommandPalette } from "./CommandPalette";
import { buildNavigationItems } from "./build-navigation-items";
import { NavigationProgress } from "./NavigationProgress";
import { NoProjectsState } from "./NoProjectsState";
import { ProjectSelector } from "./ProjectSelector";
import { resolveActiveNav } from "./resolve-active-nav";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";
import { useShellData } from "./use-shell-data";

const DATA_MODE = process.env.NEXT_PUBLIC_DATA_SOURCE === "memory" ? "demo" : "live";
// Pantallas que muestran datos de un proyecto: esperan a que haya uno elegido.
const PROJECT_ROUTES = ["/plan", "/audit", "/dashboard", "/review", "/report"];

function isProjectRoute(pathname: string): boolean {
  return PROJECT_ROUTES.some((route) => pathname === route || pathname.startsWith(`${route}/`));
}

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const pathname = usePathname();
  const { user } = useSession();
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [isPaletteOpen, setIsPaletteOpen] = useState(false);
  const [isCreateProjectOpen, setIsCreateProjectOpen] = useState(false);
  const selection = useProjectSelection(user !== null);
  // El modo demo trabaja en memoria con un solo proyecto: crear proyectos necesita el servidor.
  const canCreateProject = DATA_MODE === "live" && hasPermission(user?.permissions, "plan", "write");
  const canChangeProjectStatus = DATA_MODE === "live" && hasPermission(user?.permissions, "plan", "approve");
  const canChoosePaymentMode = DATA_MODE === "live" && hasPermission(user?.permissions, "budget", "write");
  const canSeeAmounts = hasPermission(user?.permissions, "budget", "read");
  const projectSelection = useMemo(
    () => ({
      ...selection,
      canCreateProject,
      canChangeProjectStatus,
      canChoosePaymentMode,
      canSeeAmounts,
      openCreateProject: () => setIsCreateProjectOpen(true),
    }),
    [selection, canCreateProject, canChangeProjectStatus, canChoosePaymentMode, canSeeAmounts],
  );
  const hasSelectedProject = projectSelection.selectedProject !== null;
  const { data } = useShellData(user !== null && hasSelectedProject);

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
  const { barItems, menuItems } = useMemo(() => splitBottomNavItems(navigationItems), [navigationItems]);
  const { primaryItems, accountItems } = useMemo(() => splitAccountNavItems(navigationItems), [navigationItems]);
  const activeHref = navigationItems[activeIndex]?.href;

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

  function renderContent() {
    if (!isProjectRoute(pathname))
      return children;

    if (!projectSelection.hasLoaded && projectSelection.error)
      return <ErrorState message={projectSelection.error} onRetry={projectSelection.reload} />;

    if (!projectSelection.hasLoaded)
      return <PageSkeleton />;

    if (projectSelection.projects.length === 0)
      return <NoProjectsState onCreateProject={canCreateProject ? projectSelection.openCreateProject : undefined} />;

    if (!hasSelectedProject)
      return <PageSkeleton />;

    return children;
  }

  const crumbs = buildBreadcrumb(navigationItems, activeIndex, user.tenant.name);
  const pendingReviewCount = data?.evidences.filter((evidence) => evidence.status === "pendiente").length ?? 0;

  return (
    <div className="fixed inset-0 flex overflow-hidden bg-canvas bg-workspace-canvas text-content print:static print:block print:overflow-visible print:bg-white">
      <NavigationProgress />

      <Sidebar
        items={primaryItems}
        activeIndex={primaryItems.findIndex((item) => item.href === activeHref)}
        accountItems={accountItems}
        activeHref={activeHref}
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
          menuItems={menuItems}
          activeHref={navigationItems[activeIndex]?.href}
          dataMode={DATA_MODE}
          pendingReviewCount={pendingReviewCount}
          today={hasSelectedProject ? data?.overview.today ?? null : null}
          hasCutoffDate={Boolean(projectSelection.selectedProject?.cutoffDate)}
          projectSelector={(
            <ProjectSelector
              projects={projectSelection.projects}
              selectedProjectId={projectSelection.selectedProject?.id ?? null}
              onChange={projectSelection.selectProject}
              onCreate={canCreateProject ? projectSelection.openCreateProject : undefined}
            />
          )}
          projects={projectSelection.projects}
          selectedProjectId={projectSelection.selectedProject?.id ?? null}
          onSelectProject={projectSelection.selectProject}
          onCreateProject={canCreateProject ? projectSelection.openCreateProject : undefined}
          onSearchClick={() => setIsPaletteOpen(true)}
        />

        <div className="flex min-h-0 flex-1 print:block">
          <SecondarySidebarSlot />

          <main className="flex min-h-0 min-w-0 flex-1 flex-col overflow-y-auto overflow-x-hidden pb-[calc(5rem+env(safe-area-inset-bottom))] print:block print:overflow-visible print:pb-0 md:pb-0">
            <ProjectSelectionProvider value={projectSelection}>
              {renderContent()}
            </ProjectSelectionProvider>
          </main>
        </div>
      </div>

      <BottomNav items={barItems} activeHref={navigationItems[activeIndex]?.href} />

      <ProjectFormModal
        isOpen={isCreateProjectOpen}
        onClose={() => setIsCreateProjectOpen(false)}
        onSubmit={(values) => projectSelection.createProject({
          name: values.name.trim(),
          address: values.address.trim() || null,
          startDate: values.startDate || null,
          endDate: values.endDate || null,
        })}
      />

      <CommandPalette
        isOpen={isPaletteOpen}
        commands={commands}
        onClose={() => setIsPaletteOpen(false)}
      />
    </div>
  );
}
