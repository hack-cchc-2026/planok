import { NAVIGATION_ITEMS } from "./navigation-items";

const FALLBACK_TITLE = "Probee";

export function resolvePageTitle(pathname: string): string {
  const allItems = Object.values(NAVIGATION_ITEMS).flat();
  const matchingItem = allItems.find((item) => item.href === pathname);

  return matchingItem?.label ?? FALLBACK_TITLE;
}
