"use client";

import { useEffect, useRef } from "react";

import type { NavItem } from "./nav-types";
import { NavItemLink } from "./NavItemLink";

interface BottomNavProps {
  items: readonly NavItem[];
  activeHref: string | undefined;
}

const HEIGHT_VARIABLE = "--bottom-nav-height";

export function BottomNav({ items, activeHref }: BottomNavProps) {
  const navRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const nav = navRef.current;

    if (!nav || typeof ResizeObserver === "undefined")
      return;

    const root = document.documentElement;
    const observer = new ResizeObserver(() => root.style.setProperty(HEIGHT_VARIABLE, `${nav.offsetHeight}px`));

    observer.observe(nav);

    return () => {
      observer.disconnect();
      root.style.removeProperty(HEIGHT_VARIABLE);
    };
  }, []);

  return (
    <nav
      ref={navRef}
      aria-label="Navegación principal"
      className="fixed inset-x-0 bottom-0 z-20 border-t border-line/[0.08] bg-surface/85 backdrop-blur-md print:hidden md:hidden"
    >
      <div className="flex items-stretch gap-1 px-2 pb-[env(safe-area-inset-bottom)] pt-1.5">
        {items.map((item) => (
          <NavItemLink
            key={item.label}
            item={item}
            isActive={item.href === activeHref}
            layout="bottom"
          />
        ))}
      </div>
    </nav>
  );
}
