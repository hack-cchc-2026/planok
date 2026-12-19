
export type Result = "cumple" | "observado" | "no_ejecutado";

export type EvidenceStatus = "pendiente" | "verificada" | "rechazada";

export type Flag =
  | "foto_repetida"
  | "fuera_de_zona"
  | "foto_antigua"
  | "sin_ubicacion";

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
  tenant: TenantSummary;
  enabledModules: ModuleKey[];
  permissions: Permissions;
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
}

/** Datos para crear un proyecto: nace en borrador y se activa solo si se pide. */
export interface ProjectDraft {
  name: string;
  activate: boolean;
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
}

export interface WorkItem {
  id: string;
  zoneId: string;
  name: string;
  /** Peso en centésimas de punto: 10.000 es el 100% de la obra. */
  weightBp: number;
  plannedDate: string;
  criteria: string[];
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
  photos: Photo[];
  /** Videos y audios que adjuntó un agente MCP o el asistente. Puede faltar en datos antiguos. */
  media?: EvidenceMedia[];
  result: Result;
  criteriaMet: string[];
  comment: string;
  flags: Flag[];
  status: EvidenceStatus;
  registeredAt: string;
  reviewedBy: string | null;
  reviewedAt: string | null;
  rejectionReason: string | null;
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
  zoneId: string;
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
  zoneId: string;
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
  zoneId: string;
  photoUrl: string;
  reviewedBy: string | null;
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
}

export interface EvidenceReviewRequest {
  evidenceId: string;
  status: EvidenceStatus;
  rejectionReason?: string;
}
