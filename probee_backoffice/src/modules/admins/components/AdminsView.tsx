"use client";

import { Plus } from "lucide-react";
import { useCallback, useState, type FormEvent } from "react";
import { usePlatformApi, useSession } from "@/core/session";
import { ApiError, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { formatDate } from "@/shared/lib/format/format-date";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Button, Card, ErrorState, Field, FormError, LoadingState, Modal, PageHeader } from "@/shared/ui";
import type { PlatformAdmin } from "@/types/platform";

const MIN_PASSWORD_LENGTH = 8;

export function AdminsView() {
  const api = usePlatformApi();
  const { session } = useSession();
  const load = useCallback(() => api.listAdmins(), [api]);
  const { data, error, isLoading, reload, setData } = useAsyncData(load);
  const [isCreating, setIsCreating] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  function upsert(saved: PlatformAdmin) {
    const admins = data ?? [];
    const exists = admins.some((item) => item.id === saved.id);
    setData(exists ? admins.map((item) => (item.id === saved.id ? saved : item)) : [...admins, saved]);
  }

  async function toggleActive(admin: PlatformAdmin) {
    setActionError(null);
    try {
      upsert(await api.updateAdmin(admin.id, { isActive: !admin.isActive }));
    } catch (caughtError) {
      setActionError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Administradores de plataforma"
        description="Personas que administran Probee. Son cuentas distintas de los usuarios de las organizaciones."
        action={(
          <Button onClick={() => setIsCreating(true)}>
            <Plus className="h-4 w-4" aria-hidden />
            Nuevo administrador
          </Button>
        )}
      />
      <FormError message={actionError} />
      {isLoading && !data && <LoadingState />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && (
        <Card>
          <ul className="divide-y divide-line/[0.06]">
            {data.map((admin) => {
              const isSelf = admin.id === session?.admin.id;
              return (
                <li key={admin.id} className="flex flex-wrap items-center gap-3 px-5 py-3">
                  <div className="min-w-0 flex-1">
                    <p className="flex items-center gap-2 font-medium text-content-strong">
                      {admin.name}
                      {isSelf && <Badge tone="brand">Tú</Badge>}
                      {!admin.isActive && <Badge tone="danger">Desactivado</Badge>}
                    </p>
                    <p className="truncate text-sm text-content-muted">{`${admin.email} · desde ${formatDate(admin.createdAt)}`}</p>
                  </div>
                  {!isSelf && (
                    <Button size="sm" variant="ghost" onClick={() => toggleActive(admin)}>
                      {admin.isActive ? "Desactivar" : "Activar"}
                    </Button>
                  )}
                </li>
              );
            })}
          </ul>
        </Card>
      )}
      {isCreating && (
        <CreateAdminModal
          onClose={() => setIsCreating(false)}
          onCreated={(admin) => {
            upsert(admin);
            setIsCreating(false);
          }}
        />
      )}
    </div>
  );
}

function CreateAdminModal({ onClose, onCreated }: { onClose: () => void; onCreated: (admin: PlatformAdmin) => void }) {
  const api = usePlatformApi();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!name.trim() || !email.trim()) {
      setError("Escribe el nombre y el correo.");
      return;
    }
    if (password.length < MIN_PASSWORD_LENGTH) {
      setError(`La contraseña debe tener al menos ${MIN_PASSWORD_LENGTH} caracteres.`);
      return;
    }
    setIsSaving(true);
    setError(null);
    try {
      onCreated(await api.createAdmin({ name: name.trim(), email: email.trim(), password }));
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal isOpen title="Nuevo administrador" description="Tendrá acceso completo al backoffice." onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
        <Field id="admin-name" label="Nombre" value={name} maxLength={80} onChange={(event) => setName(event.target.value)} />
        <Field id="admin-email" label="Correo" type="email" value={email} onChange={(event) => setEmail(event.target.value)} />
        <Field id="admin-password" label="Contraseña inicial" type="password" autoComplete="new-password" value={password} onChange={(event) => setPassword(event.target.value)} hint={`Al menos ${MIN_PASSWORD_LENGTH} caracteres.`} />
        <FormError message={error} />
        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={onClose}>Cancelar</Button>
          <Button type="submit" disabled={isSaving}>{isSaving ? "Creando…" : "Crear administrador"}</Button>
        </div>
      </form>
    </Modal>
  );
}
