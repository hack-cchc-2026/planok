import type { PaymentMode } from "./payment";
import type { WorkItemKind } from "./project-import";

export type Result = "cumple" | "observado" | "no_ejecutado";

export type EvidenceStatus = "pendiente" | "verificada" | "rechazada";

export type Flag =
  | "foto_repetida"
  | "fuera_de_zona"
  | "foto_antigua"
  | "sin_ubicacion"
  | "sin_geocerca";

export type WorkItemStatus =
  | "cumplida"
  | "observada"
  | "en_revision"
  | "atrasada"
  | "pendiente";

export type WorkItemStatusNote = "observada" | "en_revision";

export type ModuleKey =
  | "plan"
  | "evidence"
  | "review"
  | "dashboard"
  | "report"
  | "budget"
  | "users"
  | "assistant"
  | "mcp";

export type PermissionAction = "read" | "write" | "approve";

export type Permissions = Partial<Record<ModuleKey, PermissionAction[]>>;

export interface TenantSummary {
  id: string;
  slug: string;
  name: string;
}

export interface SessionUser {
  id: string;
  name: string;
  email: string;
  /** Empresa de la persona (mandante, constructora, ITO...). */
  company?: string | null;
  tenant: TenantSummary;
  enabledModules: ModuleKey[];
  /** Permisos de la organización (todos los proyectos), o los del proyecto elegido ya sumados en la sesión. */
  permissions: Permissions;
  /** Permisos que se suman en cada proyecto, por id de proyecto. */
  projectPermissions?: Record<string, Permissions>;
}

export interface Session {
  accessToken: string;
  expiresAt: number;
  user: SessionUser;
  /** Proyecto elegido en el selector del topbar. */
  projectId?: string | null;
}

export interface Geofence {
  lat: number;
  lon: number;
  radiusM: number;
}

export type ProjectStatus = "borrador" | "activo" | "archivado";

export interface ProjectSummary {
  id: string;
  name: string;
  status: ProjectStatus;
  cutoffDate: string | null;
  address?: string | null;
  startDate?: string | null;
  endDate?: string | null;
  /** Cómo se pagan las partidas en los estados de pago. */
  paymentMode?: PaymentMode;
  /** La obra está ubicada (geocerca con centro real). */
  hasGeofence?: boolean;
  /** "address": ubicada desde su dirección; "manual": a mano. */
  geofenceSource?: string | null;
  /** Lugar del mapa al que corresponde la dirección. */
  geofenceLabel?: string | null;
}

/** Proyecto en la lista de la organización, con lo que muestra su tarjeta. */
export interface ProjectCard extends ProjectSummary {
  /** Fecha de trabajo: la de corte o la de hoy. */
  today: string;
  workItemCount: number;
  actualProgress: number;
  plannedProgress: number;
}

/** Datos para crear un proyecto: nace en borrador. */
export interface ProjectDraft {
  name: string;
  address: string | null;
  startDate: string | null;
  endDate: string | null;
}

/** Cambios de un proyecto: solo se envían los campos que cambian; null borra un dato opcional. */
export interface ProjectChanges {
  name?: string;
  address?: string | null;
  startDate?: string | null;
  endDate?: string | null;
  cutoffDate?: string | null;
  status?: ProjectStatus;
  paymentMode?: PaymentMode;
}

export interface Project extends ProjectSummary {
  geofence: Geofence;
}

export interface FloorPlan {
  left: number;
  top: number;
  width: number;
  height: number;
}

export interface Zone {
  id: string;
  name: string;
  floorPlan: FloorPlan;
  /** Lámina donde se dibujó; sin lámina es el plano propio del auditorio. */
  sheetId?: string | null;
}

export interface WorkItem {
  id: string;
  zoneId: string | null;
  name: string;
  /** Peso en centésimas de punto: 10.000 es el 100% de la obra. */
  weightBp: number;
  plannedDate: string;
  criteria: string[];
  /** Datos que llegan de la Gantt importada; el auditorio de demostración no los tiene. */
  edtCode?: string | null;
  chapter?: string | null;
  level?: number | null;
  plannedStart?: string | null;
  declaredPct?: number | null;
  kind?: WorkItemKind;
  source?: string | null;
  /** Origen de los criterios aceptados desde una propuesta: texto → "ELE-01 · EL-TABL". */
  criteriaSources?: Record<string, string>;
}

export interface ProjectOverview {
  project: Project;
  /** Fecha de trabajo: la fecha de corte o, sin ella, hoy en Chile. */
  today: string;
  zones: Zone[];
  workItems: WorkItem[];
}

export interface Photo {
  url: string;
  hash: string;
  perceptualHash: string | null;
  lat: number | null;
  lon: number | null;
  capturedAt: string;
}

export interface EvidenceMedia {
  url: string;
  mediaType: "video" | "audio";
  kind: string;
  filename: string;
  sizeBytes: number;
  sha256: string;
  addedBy: string;
  addedAt: string;
  lat?: number | null;
  lon?: number | null;
  capturedAt?: string | null;
}

export interface Evidence {
  id: string;
  workItemId: string;
  auditor: string;
  /** Empresa de quien registró, como era en ese momento. */
  auditorCompany?: string | null;
  photos: Photo[];
  /** Videos y audios que adjuntó un agente MCP o el asistente. Puede faltar en datos antiguos. */
  media?: EvidenceMedia[];
  result: Result;
  /** Lo que declaró el auditor, si quien revisó confirmó con otro resultado. */
  declaredResult?: Result | null;
  criteriaMet: string[];
  comment: string;
  flags: Flag[];
  status: EvidenceStatus;
  registeredAt: string;
  reviewedBy: string | null;
  reviewedByCompany?: string | null;
  reviewedAt: string | null;
  rejectionReason: string | null;
  /** % de la partida que se vio ejecutado; solo en proyectos que pagan por avance parcial. */
  progressPct?: number | null;
}

export interface EvidenceFilters {
  status?: EvidenceStatus;
  workItemId?: string;
}

export interface CurvePoint {
  day: string;
  planned: number;
  actual: number;
}

export interface LateWorkItem {
  workItemId: string;
  zoneId: string | null;
  name: string;
  plannedDate: string;
  daysLate: number;
}

export interface Dashboard {
  actualProgress: number;
  plannedProgress: number;
  deviationPoints: number;
  deviationDays: number;
  curve: CurvePoint[];
  lateWorkItems: LateWorkItem[];
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
}

export type ZoneTone = "rojo" | "amarillo" | "verde" | "gris";

export type ReportFindingKind = "advertencia" | "observada";

export interface ReportZone {
  zoneId: string | null;
  name: string;
  plannedPct: number;
  actualPct: number;
  lateCount: number;
  tone: ZoneTone;
}

export interface ReportFinding {
  kind: ReportFindingKind;
  evidenceId: string;
  workItemId: string;
  workItemName: string;
  flag: Flag | null;
  explanation: string;
}

export interface BackingEvidence {
  evidenceId: string;
  workItemId: string;
  workItemName: string;
  zoneId: string | null;
  photoUrl: string;
  reviewedBy: string | null;
  reviewedByCompany?: string | null;
  verifiedAt: string;
}

export interface Report {
  projectName: string;
  today: string;
  generatedBy: string;
  plannedProgress: number;
  actualProgress: number;
  deviationPoints: number;
  deviationDays: number;
  curve: CurvePoint[];
  zones: ReportZone[];
  statusCounts: Record<WorkItemStatus, number>;
  lateWorkItems: LateWorkItem[];
  statusNotes: Record<string, WorkItemStatusNote[]>;
  findings: ReportFinding[];
  backingEvidences: BackingEvidence[];
}

export interface PreparedPhoto {
  id: string;
  file: Blob;
  previewUrl: string;
  hash: string;
  lat: number | null;
  lon: number | null;
  capturedAt: string;
}

export interface EvidenceDraft {
  workItemId: string;
  result: Result;
  criteriaMet: string[];
  comment: string;
  photos: PreparedPhoto[];
  /** Obligatorio si el proyecto paga por avance parcial (1 a 100). */
  progressPct?: number | null;
}

export interface EvidenceReviewRequest {
  evidenceId: string;
  status: EvidenceStatus;
  rejectionReason?: string;
  /** Al confirmar en un proyecto que paga por avance parcial: % de la partida (0 a 100). */
  progressPct?: number | null;
  /** Al confirmar: el resultado final si no coincide con el que declaró el auditor. */
  result?: Result;
}
