import type { WorkItemStatus } from "@/types";

export type WorkItemSortField = "planned" | "weight" | "name";

export interface WorkItemSort {
  field: WorkItemSortField;
  direction: "asc" | "desc";
}

export const DEFAULT_WORK_ITEM_SORT: WorkItemSort = { field: "planned", direction: "asc" };

export interface WorkItemSortOption {
  sort: WorkItemSort;
  label: string;
}

export const WORK_ITEM_SORT_OPTIONS: readonly WorkItemSortOption[] = [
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

export interface WorkItemFilters {
  query: string;
  zoneId: string | null;
  status: WorkItemStatus | null;
}
