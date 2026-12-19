import type { Role } from "@/types";

export const ROLES: readonly Role[] = ["auditor", "revisor", "mandante"];

export const ROLE_LABELS: Record<Role, string> = {
  auditor: "Auditor",
  revisor: "Revisor",
  mandante: "Mandante",
};

export const ROLE_DESCRIPTIONS: Record<Role, string> = {
  auditor: "Toma fotos y registra el avance de cada partida.",
  revisor: "Confirma o rechaza las evidencias dudosas.",
  mandante: "Consulta el avance y el informe. Solo lectura.",
};

export const ROLE_HOME_PATHS: Record<Role, string> = {
  auditor: "/plan",
  revisor: "/dashboard",
  mandante: "/dashboard",
};
