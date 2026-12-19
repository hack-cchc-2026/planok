"use client";

import { Plus } from "lucide-react";
import { useMemo, useState } from "react";

import { SecondarySidebarPanel } from "@/shared/ui";

import { filterPlanTree, MAIN_PLAN_NODE_ID, type PlanTreeNode } from "../../lib";
import { PlanTreeRow } from "./PlanTreeRow";

interface PlanSidebarProps {
  tree: PlanTreeNode;
  selectedZoneId: string | null;
  onSelectZone: (zoneId: string | null) => void;
  onCollapse: () => void;
  isEmbedded?: boolean;
}

const INITIAL_EXPANDED_IDS = ["project", MAIN_PLAN_NODE_ID];

function collectIds(node: PlanTreeNode): string[] {
  return [node.id, ...node.children.flatMap(collectIds)];
}

export function PlanSidebar({
  tree,
  selectedZoneId,
  onSelectZone,
  onCollapse,
  isEmbedded = false,
}: PlanSidebarProps) {
  const [query, setQuery] = useState("");
  const [toggledIds, setToggledIds] = useState<ReadonlySet<string>>(new Set(INITIAL_EXPANDED_IDS));

  const visibleTree = useMemo(() => filterPlanTree(tree, query), [tree, query]);
  const isSearching = query.trim().length > 0;

  const expandedIds = useMemo<ReadonlySet<string>>(
    () => (isSearching && visibleTree ? new Set(collectIds(visibleTree)) : toggledIds),
    [isSearching, visibleTree, toggledIds],
  );

  const selectedNodeId = selectedZoneId ?? MAIN_PLAN_NODE_ID;
  const ancestorIds = useMemo<ReadonlySet<string>>(
    () => new Set(selectedZoneId ? ["project", MAIN_PLAN_NODE_ID] : ["project"]),
    [selectedZoneId],
  );

  function handleToggle(nodeId: string) {
    setToggledIds((current) => {
      const next = new Set(current);

      if (next.has(nodeId))
        next.delete(nodeId);
      else
        next.add(nodeId);

      return next;
    });
  }

  function handleSelect(node: PlanTreeNode) {
    onSelectZone(node.zoneId);
  }

  return (
    <SecondarySidebarPanel
      label="Planos del proyecto"
      title="Planos"
      collapseLabel="Ocultar el panel de planos"
      searchValue={query}
      searchPlaceholder="Buscar plano o recinto…"
      isEmbedded={isEmbedded}
      onSearchChange={setQuery}
      onCollapse={onCollapse}
    >
      <div className="flex items-center justify-between px-1">
        <p className="text-[0.6875rem] font-semibold uppercase tracking-[0.08em] text-content-faint">
          Estructura
        </p>

        <button
          type="button"
          aria-disabled="true"
          title="Disponible próximamente"
          className="flex cursor-not-allowed items-center gap-1.5 rounded-lg px-1.5 py-1 text-sm font-medium text-content-muted"
        >
          <Plus className="h-4 w-4" aria-hidden />
          Nuevo plano
        </button>
      </div>

      <nav aria-label="Estructura de planos" className="-mx-1 min-h-0 flex-1 overflow-y-auto px-1 pb-4">
        {visibleTree
          ? (
              <ul className="flex flex-col gap-0.5">
                <PlanTreeRow
                  node={visibleTree}
                  depth={0}
                  expandedIds={expandedIds}
                  selectedNodeId={selectedNodeId}
                  ancestorIds={ancestorIds}
                  onToggle={handleToggle}
                  onSelect={handleSelect}
                />
              </ul>
            )
          : (
              <p className="px-2 py-6 text-center text-sm text-content-muted">
                No encontramos planos ni recintos con ese nombre.
              </p>
            )}
      </nav>
    </SecondarySidebarPanel>
  );
}
