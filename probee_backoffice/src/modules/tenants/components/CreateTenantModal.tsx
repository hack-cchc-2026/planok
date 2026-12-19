"use client";

import { useState, type FormEvent } from "react";
import { ApiError, type PlatformApi, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { suggestSlug, validateSlug } from "@/shared/lib/slug";
import { Button, Checkbox, Field, FormError, Modal } from "@/shared/ui";
import type { ModuleCatalogItem, ModuleKey, Tenant } from "@/types/platform";
import { ModuleChecklist } from "./ModuleChecklist";

interface CreateTenantModalProps {
  api: PlatformApi;
  catalog: ModuleCatalogItem[];
  isOpen: boolean;
  onClose: () => void;
  onCreated: (tenant: Tenant) => void;
}

export function CreateTenantModal({ api, catalog, isOpen, onClose, onCreated }: CreateTenantModalProps) {
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [isSlugEdited, setIsSlugEdited] = useState(false);
  const [modules, setModules] = useState<ModuleKey[]>(catalog.map((item) => item.module));
  const [loadDemoData, setLoadDemoData] = useState(false);
  const [slugError, setSlugError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  function handleNameChange(value: string) {
    setName(value);
    if (!isSlugEdited)
      setSlug(suggestSlug(value));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const validation = validateSlug(slug);
    setSlugError(validation);
    if (!name.trim()) {
      setError("Escribe el nombre de la organización.");
      return;
    }
    if (validation)
      return;

    setIsSaving(true);
    setError(null);
    try {
      const tenant = await api.createTenant({ name: name.trim(), slug, enabledModules: modules, loadDemoData });
      onCreated(tenant);
    } catch (caughtError) {
      if (caughtError instanceof ApiError && caughtError.field === "slug")
        setSlugError(caughtError.message);
      else
        setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal isOpen={isOpen} title="Nueva organización" description="Cada organización tiene sus propios datos, usuarios y permisos." onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-5">
        <Field id="tenant-name" label="Nombre" value={name} maxLength={120} onChange={(event) => handleNameChange(event.target.value)} placeholder="Constructora Sur" />
        <Field
          id="tenant-slug"
          label="Identificador (slug)"
          value={slug}
          maxLength={40}
          autoCapitalize="none"
          spellCheck={false}
          onChange={(event) => {
            setIsSlugEdited(true);
            setSlug(event.target.value.toLowerCase());
          }}
          hint="Las personas lo escriben al ingresar. No se puede cambiar después."
          error={slugError}
        />
        <div className="flex flex-col gap-2">
          <p className="text-sm font-medium text-content-strong">Módulos habilitados</p>
          <ModuleChecklist catalog={catalog} selected={modules} onChange={setModules} />
        </div>
        <Checkbox
          label="Cargar el proyecto de ejemplo (auditorio)"
          description="Crea los cinco recintos, las 15 partidas y las siete evidencias de la demo."
          checked={loadDemoData}
          onChange={(event) => setLoadDemoData(event.target.checked)}
        />
        <FormError message={error} />
        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={onClose}>Cancelar</Button>
          <Button type="submit" disabled={isSaving}>{isSaving ? "Creando…" : "Crear organización"}</Button>
        </div>
      </form>
    </Modal>
  );
}
