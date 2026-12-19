"use client";

import { useState, type FormEvent } from "react";
import { ApiError, type PlatformApi, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { limitToEnabledModules } from "@/shared/lib/permissions";
import { Button, Field, FormError, Modal } from "@/shared/ui";
import type { ModuleCatalogItem, Permissions, Tenant, TenantUser } from "@/types/platform";
import { PermissionMatrix } from "./PermissionMatrix";

const MIN_PASSWORD_LENGTH = 8;

interface TenantUserModalProps {
  api: PlatformApi;
  tenant: Tenant;
  catalog: ModuleCatalogItem[];
  user: TenantUser | null;
  onClose: () => void;
  onSaved: (user: TenantUser) => void;
}

export function TenantUserModal({ api, tenant, catalog, user, onClose, onSaved }: TenantUserModalProps) {
  const isNew = user === null;
  const [name, setName] = useState(user?.name ?? "");
  const [email, setEmail] = useState(user?.email ?? "");
  const [password, setPassword] = useState("");
  const [permissions, setPermissions] = useState<Permissions>(
    limitToEnabledModules(user?.permissions ?? {}, tenant.enabledModules),
  );
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!name.trim() || (isNew && !email.trim())) {
      setError("Escribe el nombre y el correo.");
      return;
    }
    if ((isNew || password) && password.length < MIN_PASSWORD_LENGTH) {
      setError(`La contraseña debe tener al menos ${MIN_PASSWORD_LENGTH} caracteres.`);
      return;
    }

    setIsSaving(true);
    setError(null);
    try {
      let saved: TenantUser;
      if (isNew) {
        saved = await api.createTenantUser(tenant.id, { name: name.trim(), email: email.trim(), password, permissions });
      } else {
        await api.updateTenantUser(tenant.id, user.id, {
          name: name.trim() !== user.name ? name.trim() : undefined,
          password: password || undefined,
        });
        saved = await api.replaceTenantUserPermissions(tenant.id, user.id, permissions);
      }
      onSaved(saved);
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal
      isOpen
      title={isNew ? "Nuevo usuario" : `Editar a ${user.name}`}
      description={`Organización ${tenant.name} (${tenant.slug}). Los permisos aplican solo a los módulos habilitados.`}
      onClose={onClose}
    >
      <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field id="user-name" label="Nombre" value={name} maxLength={80} onChange={(event) => setName(event.target.value)} />
          <Field id="user-email" label="Correo" type="email" value={email} disabled={!isNew} onChange={(event) => setEmail(event.target.value)} />
        </div>
        <Field
          id="user-password"
          label={isNew ? "Contraseña inicial" : "Nueva contraseña"}
          type="password"
          autoComplete="new-password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          hint={isNew ? `Al menos ${MIN_PASSWORD_LENGTH} caracteres. Entrégala por un canal seguro.` : "Déjala vacía para no cambiarla."}
        />
        <div className="flex flex-col gap-2">
          <p className="text-sm font-medium text-content-strong">Permisos por módulo</p>
          <p className="text-sm text-content-muted">Registrar, cambiar o aprobar incluyen ver. Quitar «Ver» quita el módulo completo.</p>
          <PermissionMatrix catalog={catalog} enabledModules={tenant.enabledModules} permissions={permissions} onChange={setPermissions} />
        </div>
        <FormError message={error} />
        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={onClose}>Cancelar</Button>
          <Button type="submit" disabled={isSaving}>{isSaving ? "Guardando…" : isNew ? "Crear usuario" : "Guardar cambios"}</Button>
        </div>
      </form>
    </Modal>
  );
}
