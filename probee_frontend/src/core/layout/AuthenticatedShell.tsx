"use client";

import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";

import { useSession } from "@/shared/lib/session";
import { PageSkeleton } from "@/shared/ui";

import { AppShell } from "./AppShell";

interface AuthenticatedShellProps {
  children: ReactNode;
}

export function AuthenticatedShell({ children }: AuthenticatedShellProps) {
  const router = useRouter();
  const { actor, isReady } = useSession();

  useEffect(() => {
    if (isReady && !actor)
      router.replace("/");
  }, [isReady, actor, router]);

  if (!isReady || !actor)
    return <PageSkeleton />;

  return <AppShell>{children}</AppShell>;
}
