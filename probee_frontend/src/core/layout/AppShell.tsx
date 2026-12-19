"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { ROLE_LABELS } from "@/shared/lib/constants";
import { useSession } from "@/shared/lib/session";
import { Button } from "@/shared/ui";

import { NAVIGATION_ITEMS } from "./navigation-items";

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const pathname = usePathname();
  const { actor, signOut } = useSession();

  if (!actor)
    return null;

  const navigationItems = NAVIGATION_ITEMS[actor.role];

  return (
    <div className="min-h-screen bg-white md:flex">
      <aside className="hidden w-60 shrink-0 flex-col gap-6 border-r border-gray-200 p-6 md:flex">
        <p className="text-xl font-semibold text-blue-700">Probee</p>

        <nav aria-label="Principal" className="flex flex-col gap-2">
          {navigationItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={pathname === item.href ? "page" : undefined}
              className="flex min-h-12 items-center rounded-lg px-4 text-base text-gray-900 hover:bg-gray-100 aria-[current=page]:bg-blue-50 aria-[current=page]:font-semibold aria-[current=page]:text-blue-800"
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="mt-auto flex flex-col gap-3">
          <p className="text-base text-gray-700">
            {actor.name}
            {" · "}
            {ROLE_LABELS[actor.role]}
          </p>
          <Button variant="secondary" onClick={signOut}>
            Cambiar rol
          </Button>
        </div>
      </aside>

      <div className="flex min-h-screen flex-1 flex-col pb-20 md:pb-0">
        <header className="flex items-center justify-between border-b border-gray-200 px-4 py-3 md:hidden">
          <p className="text-lg font-semibold text-blue-700">Probee</p>

          <Button variant="secondary" onClick={signOut}>
            Cambiar rol
          </Button>
        </header>

        <main className="flex-1">{children}</main>
      </div>

      <nav
        aria-label="Principal"
        className="fixed inset-x-0 bottom-0 flex border-t border-gray-200 bg-white md:hidden"
      >
        {navigationItems.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            aria-current={pathname === item.href ? "page" : undefined}
            className="flex min-h-16 flex-1 items-center justify-center text-base text-gray-900 aria-[current=page]:font-semibold aria-[current=page]:text-blue-800"
          >
            {item.label}
          </Link>
        ))}
      </nav>
    </div>
  );
}
