import type { NavItem } from "./nav-types";

export const ACCOUNT_NAV_HREFS: readonly string[] = ["/connections", "/activity"];

export interface AccountNavSplit {
  primaryItems: NavItem[];
  accountItems: NavItem[];
}

export function splitAccountNavItems(items: readonly NavItem[]): AccountNavSplit {
  return {
    primaryItems: items.filter((item) => !ACCOUNT_NAV_HREFS.includes(item.href)),
    accountItems: items.filter((item) => ACCOUNT_NAV_HREFS.includes(item.href)),
  };
}
