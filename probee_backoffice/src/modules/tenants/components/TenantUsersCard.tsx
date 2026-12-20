"use client";

import { Plus, Users } from "lucide-react";
import { useState } from "react";
import { ApiError, type PlatformApi, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { countPermissions, limitToEnabledModules } from "@/shared/lib/permissions";
import { Badge, Button, Card, EmptyState, FormError } from "@/shared/ui";
import type { ModuleCatalogItem, Tenant, TenantUser } from "@/types/platform";
import { TenantUserModal } from "./TenantUserModal";

interface TenantUsersCardProps {
  api: PlatformApi;
  tenant: Tenant;
  catalog: ModuleCatalogItem[];
  users: TenantUser[];
  onUsersChange: (users: TenantUser[]) => void;
}

export function TenantUsersCard({ api, tenant, catalog, users, onUsersChange }: TenantUsersCardProps) {
  const [editing, setEditing] = useState<TenantUser | "new" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const moduleLabels = new Map(catalog.map((item) => [item.module, item.label]));

  function upsert(saved: TenantUser) {
    const exists = users.some((item) => item.id === saved.id);
    onUsersChange(exists ? users.map((item) => (item.id === saved.id ? saved : item)) : [...users, saved]);
    setEditing(null);
  }

  async function toggleActive(user: TenantUser) {
    setError(null);
    try {
      upsert(await api.updateTenantUser(tenant.id, user.id, { isActive: !user.isActive }));
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  return (
    <Card className="flex flex-col gap-4 p-5">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-content-strong">Usuarios y permisos</h2>
          <p className="text-sm text-content-muted">Cada usuario ve y hace solo lo que le permiten sus módulos.</p>
        </div>
        <Button size="sm" onClick={() => setEditing("new")}>
          <Plus className="h-4 w-4" aria-hidden />
          Nuevo usuario
        </Button>
      </header>
      <FormError message={error} />
      {users.length === 0 ? (
        <EmptyState icon={Users} title="Sin usuarios" message="Crea el primer usuario de esta organización." />
      ) : (
        <ul className="divide-y divide-line/[0.06]">
          {users.map((user) => {
            const effective = limitToEnabledModules(user.permissions, tenant.enabledModules);
            const modules = Object.keys(effective);
            const projectCount = Object.values(user.projectPermissions ?? {}).filter((permissions) => countPermissions(permissions) > 0).length;
            return (
              <li key={user.id} className="flex flex-wrap items-center gap-3 py-3">
                <div className="min-w-0 flex-1">
                  <p className="flex items-center gap-2 font-medium text-content-strong">
                    {user.name}
                    {!user.isActive && <Badge tone="danger">Desactivado</Badge>}
                  </p>
                  <p className="truncate text-sm text-content-muted">
                    {user.company ? `${user.email} · ${user.company}` : user.email}
                  </p>
                  <div className="mt-1.5 flex flex-wrap gap-1">
                    {modules.length === 0 && projectCount === 0 && <span className="text-xs text-content-faint">Sin permisos</span>}
                    {modules.map((module) => (
                      <Badge key={module} tone="brand">
                        {`${moduleLabels.get(module as keyof typeof effective) ?? module}: ${effective[module as keyof typeof effective]?.join(", ")}`}
                      </Badge>
                    ))}
                    {projectCount > 0 && (
                      <Badge tone="neutral">{projectCount === 1 ? "Permisos en 1 proyecto" : `Permisos en ${projectCount} proyectos`}</Badge>
                    )}
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button size="sm" variant="secondary" onClick={() => setEditing(user)}>Editar</Button>
                  <Button size="sm" variant="ghost" onClick={() => toggleActive(user)}>
                    {user.isActive ? "Desactivar" : "Activar"}
                  </Button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
      {editing !== null && (
        <TenantUserModal
          api={api}
          tenant={tenant}
          catalog={catalog}
          user={editing === "new" ? null : editing}
          onClose={() => setEditing(null)}
          onSaved={upsert}
        />
      )}
    </Card>
  );
}
