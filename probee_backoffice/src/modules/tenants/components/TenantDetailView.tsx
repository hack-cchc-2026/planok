"use client";

import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useCallback } from "react";
import { usePlatformApi } from "@/core/session";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, ErrorState, LoadingState, PageHeader } from "@/shared/ui";
import type { Tenant, TenantUser } from "@/types/platform";
import { TenantAccessCard } from "./TenantAccessCard";
import { TenantActivityCard } from "./TenantActivityCard";
import { TenantAssistantCard } from "./TenantAssistantCard";
import { TenantLlmCard } from "./TenantLlmCard";
import { TenantMcpCard } from "./TenantMcpCard";
import { TenantSettingsCard } from "./TenantSettingsCard";
import { TenantUsersCard } from "./TenantUsersCard";

export function TenantDetailView({ tenantId }: { tenantId: string }) {
  const api = usePlatformApi();

  const load = useCallback(async () => {
    const [tenant, users, catalog] = await Promise.all([
      api.getTenant(tenantId),
      api.listTenantUsers(tenantId),
      api.listModules(),
    ]);
    return { tenant, users, catalog };
  }, [api, tenantId]);
  const { data, error, isLoading, reload, setData } = useAsyncData(load);

  return (
    <div className="flex flex-col gap-6">
      <Link href="/tenants" className="inline-flex w-fit items-center gap-1.5 text-sm font-medium text-content-muted hover:text-content-strong">
        <ArrowLeft className="h-4 w-4" aria-hidden />
        Organizaciones
      </Link>
      {isLoading && !data && <LoadingState />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && (
        <>
          <PageHeader
            title={data.tenant.name}
            description={`Slug: ${data.tenant.slug} · ${data.users.length} usuarios`}
            action={<Badge tone={data.tenant.isActive ? "success" : "danger"}>{data.tenant.isActive ? "Activa" : "Desactivada"}</Badge>}
          />
          <div className="grid gap-6 xl:grid-cols-[1.4fr_1fr]">
            <TenantUsersCard
              api={api}
              tenant={data.tenant}
              catalog={data.catalog}
              users={data.users}
              onUsersChange={(users: TenantUser[]) => setData({ ...data, users })}
            />
            <div className="flex flex-col gap-6">
              <TenantSettingsCard
                key={data.tenant.id}
                api={api}
                tenant={data.tenant}
                catalog={data.catalog}
                onTenantChange={(tenant: Tenant) => setData({ ...data, tenant })}
              />
              <TenantAccessCard tenant={data.tenant} />
            </div>
          </div>
          <div className="grid gap-6 xl:grid-cols-2">
            <TenantAssistantCard
              key={`assistant-${data.tenant.id}`}
              api={api}
              tenant={data.tenant}
              onTenantChange={(tenant: Tenant) => setData({ ...data, tenant })}
            />
            <TenantLlmCard api={api} tenantId={data.tenant.id} />
          </div>
          <TenantMcpCard api={api} tenant={data.tenant} users={data.users} />
          <TenantActivityCard api={api} tenantId={data.tenant.id} users={data.users} />
        </>
      )}
    </div>
  );
}
