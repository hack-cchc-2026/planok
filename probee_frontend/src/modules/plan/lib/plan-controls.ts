import type { WorkItemStatus } from "@/types";

export type PlanViewMode = "plan" | "kanban";

export type PlanDimension = "flat" | "3d";

export type PlanSortField = "planned" | "weight" | "name";

export interface PlanSort {
  field: PlanSortField;
  direction: "asc" | "desc";
}

export const DEFAULT_PLAN_SORT: PlanSort = { field: "planned", direction: "asc" };

export interface PlanSortOption {
  sort: PlanSort;
  label: string;
}

export const PLAN_SORT_OPTIONS: readonly PlanSortOption[] = [
  { sort: { field: "planned", direction: "asc" }, label: "Plan más próximo" },
  { sort: { field: "planned", direction: "desc" }, label: "Plan más lejano" },
  { sort: { field: "weight", direction: "desc" }, label: "Mayor peso" },
  { sort: { field: "weight", direction: "asc" }, label: "Menor peso" },
  { sort: { field: "name", direction: "asc" }, label: "Nombre A–Z" },
  { sort: { field: "name", direction: "desc" }, label: "Nombre Z–A" },
];

export const STATUS_FILTER_ORDER: readonly WorkItemStatus[] = [
  "pendiente",
  "atrasada",
  "en_revision",
  "observada",
  "cumplida",
];

export interface PlanFilters {
  query: string;
  zoneId: string | null;
  status: WorkItemStatus | null;
}
