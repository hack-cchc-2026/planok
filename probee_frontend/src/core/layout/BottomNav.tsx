import { NavItemLink } from "./NavItemLink";
import type { NavigationItem } from "./navigation-items";

interface BottomNavProps {
  items: NavigationItem[];
  activeHref: string;
}

export function BottomNav({ items, activeHref }: BottomNavProps) {
  return (
    <nav
      aria-label="Principal"
      className="fixed inset-x-0 bottom-0 z-30 flex gap-1 border-t border-line/[0.08] bg-surface/95 px-2 pb-[env(safe-area-inset-bottom)] pt-1 backdrop-blur-md md:hidden"
    >
      {items.map((item) => (
        <NavItemLink
          key={item.href}
          item={item}
          isActive={item.href === activeHref}
          layout="bottom"
        />
      ))}
    </nav>
  );
}
