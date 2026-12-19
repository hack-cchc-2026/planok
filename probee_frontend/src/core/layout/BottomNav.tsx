import type { NavItem } from "./nav-types";
import { NavItemLink } from "./NavItemLink";

interface BottomNavProps {
  items: readonly NavItem[];
  activeIndex: number;
}

export function BottomNav({ items, activeIndex }: BottomNavProps) {
  return (
    <nav
      aria-label="Navegación principal"
      className="fixed inset-x-0 bottom-0 z-20 border-t border-line/[0.08] bg-surface/85 backdrop-blur-md print:hidden md:hidden"
    >
      <div className="flex items-stretch gap-1 px-2 pb-[env(safe-area-inset-bottom)] pt-1.5">
        {items.map((item, index) => (
          <NavItemLink
            key={item.label}
            item={item}
            isActive={index === activeIndex}
            layout="bottom"
          />
        ))}
      </div>
    </nav>
  );
}
