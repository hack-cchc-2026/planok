"use client";

import { Building2, LogOut, ShieldCheck, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";
import { useSession } from "@/core/session";
import { cn } from "@/shared/lib/utils";
import { BrandMark, LoadingState } from "@/shared/ui";

interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
}

const NAV_ITEMS: NavItem[] = [
  { label: "Organizaciones", href: "/tenants", icon: Building2 },
  { label: "Administradores", href: "/admins", icon: ShieldCheck },
];

export function AdminShell({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { session, isReady, signOut } = useSession();

  useEffect(() => {
    if (isReady && !session)
      router.replace("/");
  }, [isReady, session, router]);

  if (!isReady || !session) {
    return (
      <div className="p-8">
        <LoadingState />
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col bg-canvas bg-workspace-canvas md:flex-row">
      <aside className="dark flex shrink-0 flex-col gap-6 bg-space-canvas p-4 text-content md:sticky md:top-0 md:h-screen md:w-64">
        <div className="flex flex-col gap-2 px-1">
          <BrandMark className="[&_span]:text-frost-50" />
          <span className="text-xs font-semibold uppercase tracking-wider text-frost-300">Backoffice de plataforma</span>
        </div>
        <nav aria-label="Menú" className="flex gap-1 md:flex-col">
          {NAV_ITEMS.map((item) => {
            const isActive = pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={isActive ? "page" : undefined}
                className={cn(
                  "flex min-h-11 items-center gap-2.5 rounded-xl px-3 text-sm font-medium transition-colors",
                  isActive ? "bg-white/10 text-frost-50" : "text-frost-200 hover:bg-white/5 hover:text-frost-50",
                )}
              >
                <item.icon className="h-[18px] w-[18px]" aria-hidden />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="mt-auto hidden flex-col gap-2 border-t border-white/10 pt-4 md:flex">
          <div className="px-1">
            <p className="truncate text-sm font-semibold text-frost-50">{session.admin.name}</p>
            <p className="truncate text-xs text-frost-300">{session.admin.email}</p>
          </div>
          <button
            type="button"
            onClick={signOut}
            className="flex min-h-11 items-center gap-2.5 rounded-xl px-3 text-sm font-medium text-frost-200 hover:bg-white/5 hover:text-frost-50"
          >
            <LogOut className="h-[18px] w-[18px]" aria-hidden />
            Cerrar sesión
          </button>
        </div>
      </aside>
      <main className="min-w-0 flex-1 p-4 md:p-8">
        {children}
        <button type="button" onClick={signOut} className="mt-8 text-sm font-medium text-content-muted underline md:hidden">
          Cerrar sesión
        </button>
      </main>
    </div>
  );
}
