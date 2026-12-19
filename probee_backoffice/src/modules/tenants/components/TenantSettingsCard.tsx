"use client";

import { useState } from "react";
import { ApiError, type PlatformApi, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { Button, Card, Checkbox, Field, FormError } from "@/shared/ui";
import type { ModuleCatalogItem, ModuleKey, Tenant } from "@/types/platform";
import { ModuleChecklist } from "./ModuleChecklist";

interface TenantSettingsCardProps {
  api: PlatformApi;
  tenant: Tenant;
  catalog: ModuleCatalogItem[];
  onTenantChange: (tenant: Tenant) => void;
}

export function TenantSettingsCard({ api, tenant, catalog, onTenantChange }: TenantSettingsCardProps) {
  const [name, setName] = useState(tenant.name);
  const [isActive, setIsActive] = useState(tenant.isActive);
  const [modules, setModules] = useState<ModuleKey[]>(tenant.enabledModules);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  async function save() {
    if (!name.trim()) {
      setError("Escribe el nombre de la organización.");
      return;
    }
    setIsSaving(true);
    setError(null);
    setNotice(null);
    try {
      const updated = await api.updateTenant(tenant.id, { name: name.trim(), isActive, enabledModules: modules });
      onTenantChange(updated);
      setNotice("Cambios guardados.");
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  async function loadDemoData() {
    const isConfirmed = window.confirm(
      "Se reemplazará el auditorio de ejemplo de esta organización: se pierden sus partidas y evidencias. Los demás proyectos no se tocan. ¿Continuar?",
    );
    if (!isConfirmed)
      return;
    setError(null);
    setNotice(null);
    try {
      await api.loadDemoData(tenant.id);
      setNotice("Se cargó el auditorio de ejemplo. Los demás proyectos siguen igual.");
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  return (
    <Card className="flex flex-col gap-5 p-5">
      <header>
        <h2 className="text-base font-semibold text-content-strong">Configuración</h2>
        <p className="text-sm text-content-muted">Al deshabilitar un módulo, nadie de la organización lo puede usar aunque tenga el permiso.</p>
      </header>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field id="tenant-name" label="Nombre" value={name} maxLength={120} onChange={(event) => setName(event.target.value)} />
        <Field id="tenant-slug" label="Slug" value={tenant.slug} disabled hint="El slug no se cambia." />
      </div>
      <Checkbox
        label="Organización activa"
        description="Si la desactivas, nadie de la organización puede ingresar y las sesiones abiertas se cierran."
        checked={isActive}
        onChange={(event) => setIsActive(event.target.checked)}
      />
      <div className="flex flex-col gap-2">
        <p className="text-sm font-medium text-content-strong">Módulos habilitados</p>
        <ModuleChecklist catalog={catalog} selected={modules} onChange={setModules} />
      </div>
      <FormError message={error} />
      {notice && <p role="status" className="text-sm text-emerald-700">{notice}</p>}
      <div className="flex flex-wrap justify-between gap-2">
        <Button variant="ghost" onClick={loadDemoData}>Cargar proyecto de ejemplo</Button>
        <Button onClick={save} disabled={isSaving}>{isSaving ? "Guardando…" : "Guardar configuración"}</Button>
      </div>
    </Card>
  );
}
