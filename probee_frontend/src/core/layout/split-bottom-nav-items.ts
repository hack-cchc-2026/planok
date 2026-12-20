import type { NavItem } from "./nav-types";

export const USER_MENU_HREFS: readonly string[] = ["/dashboard", "/report", "/payments", "/connections", "/activity"];

export interface BottomNavSplit {
  barItems: NavItem[];
  menuItems: NavItem[];
}

export function splitBottomNavItems(items: readonly NavItem[]): BottomNavSplit {
  return {
    barItems: items.filter((item) => !USER_MENU_HREFS.includes(item.href)),
    menuItems: items.filter((item) => USER_MENU_HREFS.includes(item.href)),
  };
}
