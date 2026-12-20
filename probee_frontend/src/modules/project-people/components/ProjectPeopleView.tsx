"use client";

import { ArrowLeft, UserPlus, Users } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useCallback, useMemo, useState } from "react";

import { ApiError, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { useDataSource } from "@/shared/lib/data-source";
import { formatPerson } from "@/shared/lib/format";
import { useAsyncData } from "@/shared/lib/hooks";
import { hasPermission } from "@/shared/lib/permissions";
import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { useSession } from "@/shared/lib/session";
import { Badge, Button, Card, EmptyState, ErrorState, Modal, PageHeader, PageSkeleton } from "@/shared/ui";
import type { OrganizationUser, Permissions, ProjectMember } from "@/types";

import { describePermissions, hasAnyPermission } from "../lib/project-permissions";
import { ProjectPermissionsMatrix } from "./ProjectPermissionsMatrix";

interface Editing {
  userId: string;
  name: string;
  inherited: Permissions;
  permissions: Permissions;
  isNew: boolean;
}

function errorMessage(error: unknown): string {
  return error instanceof ApiError || error instanceof Error ? error.message : UNEXPECTED_ERROR_MESSAGE;
}

/** Proyectos › un proyecto › Personas: quién trabaja en el proyecto, de qué empresa y con qué permisos. */
export function ProjectPeopleView() {
  const projectId = useSearchParams().get("project") ?? "";
  const dataSource = useDataSource();
  const { user } = useSession();
  const selection = useProjectSelectionContext();
  const canRead = hasPermission(user?.permissions, "users", "read");
  const canWrite = hasPermission(user?.permissions, "users", "write");
  const project = selection?.projects.find((item) => item.id === projectId) ?? null;

  const loadMembers = useCallback(() => dataSource.listProjectMembers(projectId), [dataSource, projectId]);
  const members = useAsyncData(loadMembers, canRead && projectId !== "");
  const loadUsers = useCallback(() => dataSource.listOrganizationUsers(), [dataSource]);
  const users = useAsyncData(loadUsers, canWrite);

  const [editing, setEditing] = useState<Editing | null>(null);
  const [candidateId, setCandidateId] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const candidates = useMemo(() => {
    const withProjectPermissions = new Set(
      (members.data ?? []).filter((member) => hasAnyPermission(member.projectPermissions)).map((member) => member.userId),
    );
    return (users.data ?? []).filter((item) => item.isActive && !withProjectPermissions.has(item.id));
  }, [members.data, users.data]);

  if (!canRead)
    return <EmptyState icon={Users} title="Sin acceso" message="Para ver las personas de un proyecto necesitas el permiso de ver usuarios." />;

  if (members.error && !members.data)
    return <ErrorState message={members.error} onRetry={members.reload} />;

  if (!members.data)
    return <PageSkeleton />;

  function startAdding() {
    const candidate: OrganizationUser | undefined = candidates.find((item) => item.id === candidateId);
    if (!candidate)
      return;
    const member = members.data?.find((item) => item.userId === candidate.id);
    setError(null);
    setEditing({
      userId: candidate.id,
      name: formatPerson(candidate.name, candidate.company),
      inherited: member?.organizationPermissions ?? {},
      permissions: {},
      isNew: true,
    });
  }

  function startEditing(member: ProjectMember) {
    setError(null);
    setEditing({
      userId: member.userId,
      name: formatPerson(member.name, member.company),
      inherited: member.organizationPermissions,
      permissions: member.projectPermissions,
      isNew: false,
    });
  }

  async function save() {
    if (!editing)
      return;
    setIsSaving(true);
    setError(null);
    try {
      await dataSource.saveProjectMember(projectId, editing.userId, editing.permissions);
      setEditing(null);
      setCandidateId("");
      members.reload();
    }
    catch (caughtError) {
      setError(errorMessage(caughtError));
    }
    finally {
      setIsSaving(false);
    }
  }

  async function remove(member: ProjectMember) {
    if (!window.confirm(`${member.name} dejará de tener sus permisos en este proyecto. ¿Continuar?`))
      return;
    setError(null);
    try {
      await dataSource.removeProjectMember(projectId, member.userId);
      members.reload();
    }
    catch (caughtError) {
      setError(errorMessage(caughtError));
    }
  }

  const projectName = project?.name ?? "Proyecto";

  return (
    <div className="flex flex-col gap-6 p-4 md:p-8">
      <Link href="/projects" className="flex w-fit items-center gap-1.5 text-sm text-content-muted hover:text-content-strong">
        <ArrowLeft className="h-4 w-4" aria-hidden />
        Proyectos
      </Link>
      <PageHeader
        title={projectName}
        description="Personas que trabajan en este proyecto, de qué empresa son y qué pueden hacer aquí. Los permisos de la organización valen en todos los proyectos; los del proyecto se suman solo aquí."
      />
      <nav aria-label="Secciones del proyecto" className="flex gap-1 border-b border-line/10">
        <span aria-current="page" className="border-b-2 border-brand-600 px-3 pb-2 text-sm font-semibold text-content-strong">
          Personas
        </span>
      </nav>

      {error && (
        <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
      )}

      {canWrite && (
        <Card className="flex flex-wrap items-end gap-3 p-4">
          <div className="flex min-w-64 flex-1 flex-col gap-1.5">
            <label htmlFor="project-people-candidate" className="text-sm font-medium text-content-strong">Agregar una persona de la organización</label>
            <select
              id="project-people-candidate"
              value={candidateId}
              onChange={(event) => setCandidateId(event.target.value)}
              className="min-h-11 rounded-xl border border-line/20 bg-surface px-3 text-base text-content-strong md:text-sm"
            >
              <option value="">Elige una persona</option>
              {candidates.map((item) => (
                <option key={item.id} value={item.id}>{`${formatPerson(item.name, item.company)} · ${item.email}`}</option>
              ))}
            </select>
          </div>
          <Button onClick={startAdding} disabled={!candidateId}>
            <UserPlus className="h-5 w-5" aria-hidden />
            Agregar
          </Button>
        </Card>
      )}

      {members.data.length === 0
        ? <EmptyState icon={Users} title="Nadie trabaja aún en este proyecto" message="Agrega a una persona de la organización y elige sus permisos aquí." />
        : (
            <ul className="flex flex-col gap-3" aria-label="Personas del proyecto">
              {members.data.map((member) => (
                <li key={member.userId}>
                  <Card className="flex flex-wrap items-start justify-between gap-3 p-4">
                    <div className="flex min-w-0 flex-col gap-1">
                      <p className="flex items-center gap-2 font-semibold text-content-strong">
                        {member.name}
                        {!member.isActive && <Badge tone="danger">Desactivada</Badge>}
                      </p>
                      <p className="text-sm text-content-muted">{`${member.company ?? "Sin empresa"} · ${member.email}`}</p>
                      {hasAnyPermission(member.organizationPermissions) && (
                        <p className="text-sm text-content">{`Organización: ${describePermissions(member.organizationPermissions)}`}</p>
                      )}
                      {hasAnyPermission(member.projectPermissions) && (
                        <p className="text-sm text-content">{`En este proyecto: ${describePermissions(member.projectPermissions)}`}</p>
                      )}
                    </div>
                    {canWrite && (
                      <div className="flex gap-2">
                        <Button size="sm" variant="secondary" onClick={() => startEditing(member)} aria-label={`Cambiar permisos de ${member.name}`}>
                          Cambiar permisos
                        </Button>
                        {hasAnyPermission(member.projectPermissions) && (
                          <Button size="sm" variant="ghost" onClick={() => remove(member)} aria-label={`Quitar a ${member.name} del proyecto`}>
                            Quitar
                          </Button>
                        )}
                      </div>
                    )}
                  </Card>
                </li>
              ))}
            </ul>
          )}

      <Modal
        isOpen={editing !== null}
        title={editing?.isNew ? `Agregar a ${editing.name}` : `Permisos de ${editing?.name ?? ""}`}
        description={`En ${projectName}. Registrar o aprobar incluyen ver; quitar «Ver» quita el módulo.`}
        onClose={() => setEditing(null)}
        footer={(
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setEditing(null)}>Cancelar</Button>
            <Button onClick={save} disabled={isSaving || (editing?.isNew === true && !hasAnyPermission(editing.permissions))}>
              {isSaving ? "Guardando…" : "Guardar"}
            </Button>
          </div>
        )}
      >
        {editing && (
          <ProjectPermissionsMatrix
            enabledModules={user?.enabledModules ?? []}
            inherited={editing.inherited}
            permissions={editing.permissions}
            onChange={(permissions) => setEditing({ ...editing, permissions })}
          />
        )}
        {error && editing && <p role="alert" className="mt-3 text-sm text-red-700">{error}</p>}
      </Modal>
    </div>
  );
}
