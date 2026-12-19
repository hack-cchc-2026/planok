"use client";

import { Layers, Plus } from "lucide-react";
import { useMemo, useState } from "react";

import { SearchIcon, SidebarToggleIcon } from "@/shared/ui/icons";

import { filterPlanTree, MAIN_PLAN_NODE_ID, type PlanTreeNode } from "../../lib";
import { PlanTreeRow } from "./PlanTreeRow";

interface PlanSidebarProps {
  tree: PlanTreeNode;
  selectedZoneId: string | null;
  onSelectZone: (zoneId: string | null) => void;
  onCollapse: () => void;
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
    <aside
      aria-label="Planos del proyecto"
      className="flex h-full w-[21rem] shrink-0 flex-col gap-4 border-r border-line/[0.08] bg-panel/80 px-3 backdrop-blur-sm"
    >
      <div className="flex min-h-[57px] items-center gap-2.5 pt-3 pb-2">
        <span
          aria-hidden
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-button"
        >
          <Layers className="h-5 w-5" />
        </span>

        <span className="flex-1 truncate text-base font-bold tracking-tight text-content-strong">
          Planos
        </span>

        <button
          type="button"
          onClick={onCollapse}
          aria-label="Ocultar el panel de planos"
          className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.05] hover:text-content focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <SidebarToggleIcon className="h-5 w-5" />
        </button>
      </div>

      <div className="relative">
        <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-content-faint" />

        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Buscar plano o recinto…"
          aria-label="Buscar plano o recinto"
          className="h-11 w-full rounded-xl border border-line/15 bg-elevated pl-10 pr-3 text-sm text-content-strong shadow-sm outline-none transition placeholder:text-content-faint focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30"
        />
      </div>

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
    </aside>
  );
}
