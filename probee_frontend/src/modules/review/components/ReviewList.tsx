"use client";

import { useMemo, useState } from "react";
import { FilterIcon, SortIcon } from "@/shared/ui/icons";
import {
  OptionPopover,
  SearchField,
  ZoneSelect,
} from "@/shared/ui/work-item-toolbar";
import type { Evidence, EvidenceStatus, WorkItem, Zone } from "@/types";
import {
  DEFAULT_REVIEW_SORT,
  DEFAULT_REVIEW_STATUS,
  filterReviewEvidences,
  REVIEW_SORT_OPTIONS,
  REVIEW_STATUS_OPTIONS,
  sortEvidencesForReview,
  type ReviewSort,
} from "../lib";
import { ReviewEmptyState } from "./ReviewEmptyState";
import { ReviewEvidenceCard } from "./ReviewEvidenceCard";

interface ReviewListProps {
  zones: Zone[];
  workItems: WorkItem[];
  evidences: Evidence[];
  onSelect: (evidenceId: string) => void;
}

export function ReviewList({ zones, workItems, evidences, onSelect }: ReviewListProps) {
  const [query, setQuery] = useState("");
  const [zoneId, setZoneId] = useState<string | null>(null);
  const [status, setStatus] = useState<EvidenceStatus>(DEFAULT_REVIEW_STATUS);
  const [sort, setSort] = useState<ReviewSort>(DEFAULT_REVIEW_SORT);

  const workItemsById = useMemo(
    () => new Map(workItems.map((workItem) => [workItem.id, workItem])),
    [workItems],
  );
  const zoneNames = useMemo(
    () => new Map(zones.map((zone) => [zone.id, zone.name])),
    [zones],
  );
  const visibleEvidences = useMemo(
    () => sortEvidencesForReview(
      filterReviewEvidences(evidences, workItemsById, { query, zoneId, status }),
      sort,
    ),
    [evidences, workItemsById, query, zoneId, status, sort],
  );
  const hasActiveSearch = query.trim() !== "" || zoneId !== null;

  return (
    <div className="flex flex-col gap-4">
      <header className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between">
        <SearchField
          value={query}
          onChange={setQuery}
          placeholder="Buscar evidencia…"
          label="Buscar evidencia por partida o auditor"
        />
        <div className="flex items-center gap-2 sm:shrink-0">
          <ZoneSelect zones={zones} selectedZoneId={zoneId} onChange={setZoneId} />
          <OptionPopover
            icon={<FilterIcon className="h-[18px] w-[18px]" />}
            triggerLabel={status === DEFAULT_REVIEW_STATUS ? "Filtrar" : "Filtrar (filtro activo)"}
            dialogLabel="Filtrar por estado de la evidencia"
            options={REVIEW_STATUS_OPTIONS}
            selectedValue={status}
            isActive={status !== DEFAULT_REVIEW_STATUS}
            onChange={setStatus}
          />
          <OptionPopover
            icon={<SortIcon className="h-[18px] w-[18px]" />}
            triggerLabel="Ordenar"
            dialogLabel="Ordenar evidencias"
            options={REVIEW_SORT_OPTIONS}
            selectedValue={sort}
            onChange={setSort}
          />
        </div>
      </header>

      {visibleEvidences.length === 0
        ? <ReviewEmptyState status={status} hasActiveSearch={hasActiveSearch} />
        : (
            <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {visibleEvidences.map((evidence) => (
                <li key={evidence.id} className="flex">
                  <ReviewEvidenceCard
                    evidence={evidence}
                    workItem={workItemsById.get(evidence.workItemId)}
                    zoneName={zoneNames.get(workItemsById.get(evidence.workItemId)?.zoneId ?? "") ?? "Sin recinto"}
                    onSelect={onSelect}
                  />
                </li>
              ))}
            </ul>
          )}
    </div>
  );
}
