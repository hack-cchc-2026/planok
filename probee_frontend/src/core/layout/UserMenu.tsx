"use client";

import { ChevronsUpDown, LogOut } from "lucide-react";
import Link from "next/link";
import { useEffect, useId, useRef, useState, type ReactNode } from "react";

import { cn } from "@/shared/lib/utils";
import { useSession } from "@/shared/lib/session";
import { Avatar } from "@/shared/ui";

import type { NavItem } from "./nav-types";

interface UserMenuProps {
  variant?: "footer" | "compact";
  collapsed?: boolean;
  links?: readonly NavItem[];
  activeHref?: string;
  renderSection?: (close: () => void) => ReactNode;
}

export function UserMenu({ variant = "footer", collapsed = false, links = [], activeHref, renderSection }: UserMenuProps) {
  const { user, signOut } = useSession();
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const menuId = useId();

  useEffect(() => {
    if (!isOpen)
      return;

    function handlePointerDown(event: MouseEvent) {
      if (!containerRef.current?.contains(event.target as Node))
        setIsOpen(false);
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
        triggerRef.current?.focus();
      }
    }

    document.addEventListener("mousedown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("mousedown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  if (!user)
    return null;

  const tenantName = user.tenant.name;

  const trigger = variant === "compact"
    ? (
        <button
          ref={triggerRef}
          type="button"
          aria-haspopup="menu"
          aria-expanded={isOpen}
          aria-controls={isOpen ? menuId : undefined}
          aria-label="Menú de usuario"
          onClick={() => setIsOpen((current) => !current)}
          className="flex min-h-[44px] min-w-[44px] items-center justify-center rounded-full outline-none transition-colors duration-150 hover:bg-hover/[0.06] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <Avatar name={user.name} />
        </button>
      )
    : (
        <button
          ref={triggerRef}
          type="button"
          aria-haspopup="menu"
          aria-expanded={isOpen}
          aria-controls={isOpen ? menuId : undefined}
          aria-label="Menú de usuario"
          onClick={() => setIsOpen((current) => !current)}
          className={cn(
            "group flex min-h-[52px] w-full items-center gap-3 rounded-xl px-2.5 text-left outline-none transition-colors duration-150 hover:bg-hover/[0.06] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
            collapsed && "justify-center px-0",
          )}
        >
          <Avatar name={user.name} />

          {!collapsed && (
            <>
              <span className="flex min-w-0 flex-1 flex-col">
                <span className="truncate text-sm font-semibold text-content-strong">{user.name}</span>
                <span className="truncate text-sm text-content-muted">{tenantName}</span>
              </span>

              <ChevronsUpDown className="h-4 w-4 shrink-0 text-content-faint transition-colors group-hover:text-content-muted" aria-hidden />
            </>
          )}
        </button>
      );

  return (
    <div ref={containerRef} className="relative">
      {trigger}

      {isOpen && (
        <div
          id={menuId}
          role="menu"
          aria-label="Menú de usuario"
          className={cn(
            "absolute z-40 w-64 overflow-hidden rounded-2xl border border-line/10 bg-elevated shadow-menu motion-safe:animate-rise-in",
            variant === "compact" && "right-0 top-[calc(100%+0.5rem)]",
            variant === "footer"
            && (collapsed
              ? "bottom-0 left-[calc(100%+0.5rem)]"
              : "bottom-[calc(100%+0.5rem)] left-0"),
          )}
        >
          <div className="border-b border-line/10 px-3.5 py-3">
            <p className="truncate text-sm font-semibold text-content-strong">{user.name}</p>
            <p className="truncate text-sm text-content-muted">{user.email}</p>
            {user.company && <p className="truncate text-sm text-content-muted">{`Empresa: ${user.company}`}</p>}
            <p className="mt-1 truncate text-sm text-content-muted">
              {`Organización: ${tenantName} (${user.tenant.slug})`}
            </p>
          </div>

          {renderSection?.(() => setIsOpen(false))}
          {links.length > 0 && (
            <div className="border-b border-line/10 p-1.5">
              {links.map((link) => {
                const LinkIcon = link.icon;
                const isActive = link.href === activeHref;

                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    role="menuitem"
                    aria-current={isActive ? "page" : undefined}
                    onClick={() => setIsOpen(false)}
                    className={cn(
                      "flex min-h-11 w-full items-center gap-2.5 rounded-lg px-2.5 text-base font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:text-sm",
                      isActive ? "bg-accent/15 text-accent" : "text-content hover:bg-hover/[0.06] hover:text-content-strong",
                    )}
                  >
                    <LinkIcon className="h-[18px] w-[18px] shrink-0" aria-hidden />
                    <span>{link.label}</span>
                  </Link>
                );
              })}
            </div>
          )}
          <div className="p-1.5">
            <button
              type="button"
              role="menuitem"
              onClick={() => {
                setIsOpen(false);
                signOut();
              }}
              className="flex min-h-11 w-full items-center gap-2.5 rounded-lg px-2.5 text-base font-medium text-content md:text-sm outline-none transition-colors duration-150 hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
            >
              <LogOut className="h-[18px] w-[18px] shrink-0" aria-hidden />
              <span>Cerrar sesión</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
