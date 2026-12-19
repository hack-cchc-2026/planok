"use client";

import { Building2, Plus } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useState } from "react";
import { usePlatformApi } from "@/core/session";
import { formatDate } from "@/shared/lib/format/format-date";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Button, Card, EmptyState, ErrorState, LoadingState, PageHeader } from "@/shared/ui";
import { CreateTenantModal } from "./CreateTenantModal";

export function TenantsView() {
  const api = usePlatformApi();
  const router = useRouter();
  const [isCreating, setIsCreating] = useState(false);

  const load = useCallback(
    async () => {
      const [tenants, catalog] = await Promise.all([api.listTenants(), api.listModules()]);
      return { tenants, catalog };
    },
    [api],
  );
  const { data, error, isLoading, reload } = useAsyncData(load);

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Organizaciones"
        description="Cada organización (tenencia) se identifica por su slug y tiene sus propios datos, módulos y usuarios."
        action={data && (
          <Button onClick={() => setIsCreating(true)}>
            <Plus className="h-4 w-4" aria-hidden />
            Nueva organización
          </Button>
        )}
      />
      {isLoading && !data && <LoadingState />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && data.tenants.length === 0 && (
        <Card><EmptyState icon={Building2} title="Sin organizaciones" message="Crea la primera organización para empezar." /></Card>
      )}
      {data && data.tenants.length > 0 && (
        <Card className="overflow-x-auto">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead className="border-b border-line/[0.08] text-xs uppercase tracking-wide text-content-muted">
              <tr>
                <th scope="col" className="px-5 py-3 font-semibold">Organización</th>
                <th scope="col" className="px-5 py-3 font-semibold">Slug</th>
                <th scope="col" className="px-5 py-3 font-semibold">Módulos</th>
                <th scope="col" className="px-5 py-3 font-semibold">Usuarios</th>
                <th scope="col" className="px-5 py-3 font-semibold">Estado</th>
                <th scope="col" className="px-5 py-3 font-semibold">Creada</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line/[0.06]">
              {data.tenants.map((tenant) => (
                <tr key={tenant.id} className="hover:bg-hover/[0.03]">
                  <td className="px-5 py-3">
                    <Link href={`/tenants/${tenant.id}`} className="font-semibold text-brand-700 hover:underline">{tenant.name}</Link>
                  </td>
                  <td className="px-5 py-3 font-mono text-xs text-content">{tenant.slug}</td>
                  <td className="px-5 py-3 tabular">{tenant.enabledModules.length}</td>
                  <td className="px-5 py-3 tabular">{tenant.userCount}</td>
                  <td className="px-5 py-3">
                    <Badge tone={tenant.isActive ? "success" : "danger"}>{tenant.isActive ? "Activa" : "Desactivada"}</Badge>
                  </td>
                  <td className="px-5 py-3 text-content-muted">{formatDate(tenant.createdAt)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
      {data && isCreating && (
        <CreateTenantModal
          api={api}
          catalog={data.catalog}
          isOpen
          onClose={() => setIsCreating(false)}
          onCreated={(tenant) => router.push(`/tenants/${tenant.id}`)}
        />
      )}
    </div>
  );
}
