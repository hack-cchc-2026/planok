import { ChevronDown, ChevronRight } from "lucide-react";

import { cn } from "@/shared/lib/utils";

import type { PlanTreeNode } from "../../lib";
import { TreeBadge } from "./TreeBadge";

interface PlanTreeRowProps {
  node: PlanTreeNode;
  depth: number;
  expandedIds: ReadonlySet<string>;
  selectedNodeId: string;
  ancestorIds: ReadonlySet<string>;
  onToggle: (nodeId: string) => void;
  onSelect: (node: PlanTreeNode) => void;
}

export function PlanTreeRow({
  node,
  depth,
  expandedIds,
  selectedNodeId,
  ancestorIds,
  onToggle,
  onSelect,
}: PlanTreeRowProps) {
  const hasChildren = node.children.length > 0;
  const isExpanded = expandedIds.has(node.id);
  const isSelected = node.id === selectedNodeId;
  const isAncestor = ancestorIds.has(node.id);
  const ChevronIcon = isExpanded ? ChevronDown : ChevronRight;

  return (
    <li className="flex flex-col">
      <div
        className={cn(
          "group flex min-h-[44px] items-center gap-2 rounded-xl pr-2 transition-colors duration-150",
          depth === 0 ? "pl-1" : "pl-1.5",
          isSelected
            ? "bg-accent/15 text-accent shadow-[inset_0_1px_0_0_rgb(var(--line)/0.08)]"
            : "text-content hover:bg-hover/[0.06]",
        )}
      >
        <button
          type="button"
          onClick={() => onToggle(node.id)}
          aria-label={isExpanded ? `Contraer ${node.label}` : `Expandir ${node.label}`}
          aria-expanded={hasChildren ? isExpanded : undefined}
          disabled={!hasChildren}
          className={cn(
            "flex h-7 shrink-0 items-center justify-center rounded-md outline-none focus-visible:outline-2 focus-visible:outline-accent",
            hasChildren ? "w-6" : "w-0.5",
            isSelected ? "text-accent" : "text-content-faint",
            !hasChildren && "invisible",
          )}
        >
          <ChevronIcon className="h-4 w-4" aria-hidden />
        </button>

        <button
          type="button"
          onClick={() => onSelect(node)}
          aria-current={isSelected ? "true" : undefined}
          className="flex min-w-0 flex-1 items-center gap-2 py-1.5 text-left outline-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <TreeBadge label={node.badge} color={node.badgeColor} />

          <span className="flex min-w-0 flex-col">
            <span
              className={cn(
                "truncate text-sm",
                isSelected
                  ? "font-semibold text-accent"
                  : isAncestor
                    ? "font-semibold text-accent"
                    : "font-medium text-content-strong",
              )}
            >
              {node.label}
            </span>
            {node.subtitle && (
              <span className="truncate text-[0.6875rem] leading-tight text-content-muted">
                {node.subtitle}
              </span>
            )}
          </span>
        </button>

        {node.count !== null && (
          <span
            className={cn(
              "tabular min-w-[1.5rem] rounded-full px-1.5 py-0.5 text-center text-[0.6875rem] font-semibold",
              isSelected ? "bg-accent/15 text-accent" : "bg-hover/[0.07] text-content-muted",
            )}
          >
            {node.count}
          </span>
        )}
      </div>

      {hasChildren && isExpanded && (
        <ul className="ml-3 flex flex-col gap-0.5 border-l border-line/15 pl-1.5">
          {node.children.map((child) => (
            <PlanTreeRow
              key={child.id}
              node={child}
              depth={depth + 1}
              expandedIds={expandedIds}
              selectedNodeId={selectedNodeId}
              ancestorIds={ancestorIds}
              onToggle={onToggle}
              onSelect={onSelect}
            />
          ))}
        </ul>
      )}
    </li>
  );
}
