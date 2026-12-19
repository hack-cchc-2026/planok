import type { NavItem } from "./nav-types";

export function resolveActiveNav(items: readonly NavItem[], pathname: string): number {
  return items.findIndex(
    (item) => item.isAvailable && (pathname === item.href || pathname.startsWith(`${item.href}/`)),
  );
}
