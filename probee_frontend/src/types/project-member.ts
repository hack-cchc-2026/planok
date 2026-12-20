import type { Permissions } from "./domain";

/** Persona de la organización (para agregarla a un proyecto). */
export interface OrganizationUser {
  id: string;
  name: string;
  email: string;
  company?: string | null;
  isActive: boolean;
  /** Valen en todos los proyectos. */
  permissions: Permissions;
  /** Se suman en cada proyecto, por id de proyecto. */
  projectPermissions?: Record<string, Permissions>;
}

/** Persona que trabaja en un proyecto, con su empresa y sus permisos ahí. */
export interface ProjectMember {
  userId: string;
  name: string;
  email: string;
  company: string | null;
  isActive: boolean;
  /** De la organización: valen en todos los proyectos y no se cambian aquí. */
  organizationPermissions: Permissions;
  /** Dados en este proyecto. */
  projectPermissions: Permissions;
  /** La suma de ambos. */
  permissions: Permissions;
  grantedBy: string | null;
  grantedAt: string | null;
}
