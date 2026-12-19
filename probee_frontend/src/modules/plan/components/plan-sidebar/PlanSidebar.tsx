"use client";

import { Plus } from "lucide-react";
import { useMemo, useState } from "react";

import { SecondarySidebarPanel } from "@/shared/ui";

import {
  filterPlanTree,
  MAIN_PLAN_NODE_ID,
  SELECTED_PROJECT_NODE_ID,
  type PlanTreeNode,
} from "../../lib";
import { PlanTreeRow } from "./PlanTreeRow";

interface PlanSidebarProps {
  /** Un nodo por proyecto; solo el elegido trae sus planos y recintos. */
  nodes: PlanTreeNode[];
  selectedZoneId: string | null;
  onSelectZone: (zoneId: string | null) => void;
  onSelectProject?: (projectId: string) => void;
  onCreateProject?: () => void;
  onCollapse: () => void;
  isEmbedded?: boolean;
}

const INITIAL_EXPANDED_IDS = [SELECTED_PROJECT_NODE_ID, MAIN_PLAN_NODE_ID];

function collectIds(node: PlanTreeNode): string[] {
  return [node.id, ...node.children.flatMap(collectIds)];
}

export function PlanSidebar({
  nodes,
  selectedZoneId,
  onSelectZone,
  onSelectProject,
  onCreateProject,
  onCollapse,
  isEmbedded = false,
}: PlanSidebarProps) {
  const [query, setQuery] = useState("");
  const [toggledIds, setToggledIds] = useState<ReadonlySet<string>>(new Set(INITIAL_EXPANDED_IDS));

  const visibleNodes = useMemo(
    () => nodes
      .map((node) => filterPlanTree(node, query))
      .filter((node): node is PlanTreeNode => node !== null),
    [nodes, query],
  );
  const isSearching = query.trim().length > 0;

  const expandedIds = useMemo<ReadonlySet<string>>(
    () => (isSearching ? new Set(visibleNodes.flatMap(collectIds)) : toggledIds),
    [isSearching, visibleNodes, toggledIds],
  );

  const selectedNodeId = selectedZoneId ?? MAIN_PLAN_NODE_ID;
  const ancestorIds = useMemo<ReadonlySet<string>>(
    () => new Set(
      selectedZoneId ? [SELECTED_PROJECT_NODE_ID, MAIN_PLAN_NODE_ID] : [SELECTED_PROJECT_NODE_ID],
    ),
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
    // Otro proyecto: se elige y sus planos reemplazan a los del actual.
    if (node.projectId && node.id !== SELECTED_PROJECT_NODE_ID) {
      onSelectProject?.(node.projectId);
      return;
    }

    onSelectZone(node.zoneId);
  }

  return (
    <SecondarySidebarPanel
      label="Proyectos y planos"
      title="Proyectos"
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
        {visibleNodes.length > 0
          ? (
              <ul className="flex flex-col gap-0.5">
                {visibleNodes.map((node) => (
                  <PlanTreeRow
                    key={node.id}
                    node={node}
                    depth={0}
                    expandedIds={expandedIds}
                    selectedNodeId={selectedNodeId}
                    ancestorIds={ancestorIds}
                    onToggle={handleToggle}
                    onSelect={handleSelect}
                  />
                ))}
              </ul>
            )
          : (
              <p className="px-2 py-6 text-center text-sm text-content-muted">
                No encontramos proyectos, planos ni recintos con ese nombre.
              </p>
            )}

        {onCreateProject && !isSearching && (
          <button
            type="button"
            onClick={onCreateProject}
            className="mt-2 flex min-h-[44px] w-full items-center gap-2 rounded-xl px-2 text-sm font-medium text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent"
          >
            <Plus className="h-4 w-4" aria-hidden />
            Nuevo proyecto
          </button>
        )}
      </nav>
    </SecondarySidebarPanel>
  );
}
