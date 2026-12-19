import type { NavItem } from "./nav-types";

export interface Crumb {
  label: string;
  href?: string;
  current?: boolean;
}

export function buildBreadcrumb(
  items: readonly NavItem[],
  activeIndex: number,
  projectName: string | null,
): Crumb[] {
  const activeItem = items[activeIndex];
  const crumbs: Crumb[] = [];

  if (projectName)
    crumbs.push({ label: projectName });

  crumbs.push({ label: activeItem?.label ?? "Probee", current: true });

  return crumbs;
}
