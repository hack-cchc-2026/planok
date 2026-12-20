"use client";

import { Fragment } from "react";

import { useMediaQuery } from "@/shared/lib/hooks/use-media-query";
import { cn } from "@/shared/lib/utils";
import { formatLevel } from "@/shared/lib/work-item-filters";
import type { CriteriaProposal } from "@/types";

import { canAccept, canDiscard, groupProposals, METHOD_LABELS } from "../lib";
import { CriterionActions } from "./CriterionActions";
import { DisciplineChip, SourceInfo, StatusBadge } from "./CriterionMeta";

interface CriteriaProposalsTableProps {
  proposals: CriteriaProposal[];
  canEdit: boolean;
  selectedIds: ReadonlySet<string>;
  isBusy: boolean;
  onToggle: (id: string) => void;
  onToggleAll: (ids: string[], select: boolean) => void;
  onAccept: (ids: string[]) => void;
  onDiscard: (ids: string[]) => void;
  onEdit: (proposal: CriteriaProposal) => void;
}

const HEAD_CLASS = "sticky top-0 z-10 border-b border-line/[0.08] bg-canvas px-3 py-2.5 text-left text-sm font-medium text-content-muted";
const CHECKBOX_CLASS = "h-[18px] w-[18px] cursor-pointer rounded accent-brand-600";

export function CriteriaProposalsTable({
  proposals,
  canEdit,
  selectedIds,
  isBusy,
  onToggle,
  onToggleAll,
  onAccept,
  onDiscard,
  onEdit,
}: CriteriaProposalsTableProps) {
  const isMobile = useMediaQuery("(max-width: 767px)");
  const selectable = proposals.filter((proposal) => canAccept(proposal) || canDiscard(proposal)).map((proposal) => proposal.id);
  const allSelected = selectable.length > 0 && selectable.every((id) => selectedIds.has(id));
  const columns = canEdit ? 6 : 5;
  const groups = groupProposals(proposals);
  const actionProps = { isBusy, onAccept, onDiscard, onEdit };

  function renderCheckbox(proposal: CriteriaProposal) {
    if (!canEdit || !(canAccept(proposal) || canDiscard(proposal)))
      return null;

    return (
      <input
        type="checkbox"
        aria-label={`Seleccionar «${proposal.text}»`}
        checked={selectedIds.has(proposal.id)}
        onChange={() => onToggle(proposal.id)}
        className={CHECKBOX_CLASS}
      />
    );
  }

  if (isMobile) {
    return (
      <div className="flex flex-col gap-5">
        {groups.map((group) => (
          <section key={String(group.level)} className="flex flex-col gap-3">
            <h2 className="text-sm font-semibold uppercase tracking-[0.08em] text-content-faint">
              {group.level === null ? "Todo el proyecto" : formatLevel(group.level)}
            </h2>
            {group.workItems.map((workItem) => (
              <div key={workItem.workItemId} className="flex flex-col overflow-hidden rounded-2xl border border-line/[0.08] bg-surface shadow-card">
                <p className="flex items-baseline gap-2 border-b border-line/[0.07] bg-canvas/60 px-4 py-2.5 text-sm text-content-muted">
                  <span className="tabular shrink-0 font-semibold text-content">{workItem.edtCode ?? workItem.workItemId}</span>
                  <span className="min-w-0 truncate">{workItem.workItemName}</span>
                </p>
                <ul className="divide-y divide-line/[0.06]">
                  {workItem.proposals.map((proposal) => (
                    <li key={proposal.id} className={cn("flex flex-col gap-3 px-4 py-3", selectedIds.has(proposal.id) && "bg-brand-50/50")}>
                      <div className="flex items-start gap-3">
                        {renderCheckbox(proposal) && <span className="pt-1">{renderCheckbox(proposal)}</span>}
                        <p className={cn("min-w-0 flex-1 text-base", proposal.status === "descartado" ? "text-content-muted line-through" : "text-content-strong")}>
                          {proposal.text}
                        </p>
                      </div>
                      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
                        <DisciplineChip proposal={proposal} />
                        <StatusBadge proposal={proposal} />
                      </div>
                      <div className="flex items-end justify-between gap-3">
                        <SourceInfo proposal={proposal} />
                        {canEdit && <CriterionActions proposal={proposal} {...actionProps} />}
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </section>
        ))}
      </div>
    );
  }

  return (
    <div className="max-h-[70vh] overflow-auto rounded-2xl border border-line/[0.08] bg-surface shadow-card">
      <table className="w-full min-w-[820px] table-fixed border-collapse text-sm">
        <colgroup>
          {canEdit && <col className="w-12" />}
          <col />
          <col className="w-36" />
          <col className="w-52" />
          <col className="w-32" />
          <col className={canEdit ? "w-36" : "w-28"} />
        </colgroup>
        <thead>
          <tr>
            {canEdit && (
              <th className={cn(HEAD_CLASS, "pl-4")}>
                <input
                  type="checkbox"
                  aria-label="Seleccionar todos los criterios visibles"
                  checked={allSelected}
                  disabled={selectable.length === 0}
                  onChange={() => onToggleAll(selectable, !allSelected)}
                  className={CHECKBOX_CLASS}
                />
              </th>
            )}
            <th className={cn(HEAD_CLASS, !canEdit && "pl-4")}>Criterio</th>
            <th className={HEAD_CLASS}>Disciplina</th>
            <th className={HEAD_CLASS}>Origen</th>
            <th className={HEAD_CLASS}>Estado</th>
            <th className={cn(HEAD_CLASS, "pr-4 text-right")}>{canEdit ? "Acciones" : "Método"}</th>
          </tr>
        </thead>
        <tbody>
          {groups.map((group) => (
            <Fragment key={String(group.level)}>
              <tr>
                <th
                  colSpan={columns}
                  scope="colgroup"
                  className="border-b border-line/[0.08] bg-canvas/70 px-4 py-2 text-left text-sm font-semibold uppercase tracking-[0.08em] text-content-faint"
                >
                  {group.level === null ? "Todo el proyecto" : formatLevel(group.level)}
                </th>
              </tr>
              {group.workItems.map((workItem) => (
                <Fragment key={workItem.workItemId}>
                  <tr>
                    <th colSpan={columns} scope="rowgroup" className="px-4 pb-1.5 pt-4 text-left text-sm font-medium text-content-muted">
                      <span className="tabular mr-2 rounded-md bg-canvas px-1.5 py-0.5 font-semibold text-content ring-1 ring-inset ring-line/10">
                        {workItem.edtCode ?? workItem.workItemId}
                      </span>
                      <span className="sr-only"> · </span>
                      {workItem.workItemName}
                    </th>
                  </tr>
                  {workItem.proposals.map((proposal) => (
                    <tr
                      key={proposal.id}
                      className={cn(
                        "border-b border-line/[0.05] align-middle transition-colors last:border-0 hover:bg-hover/[0.025]",
                        selectedIds.has(proposal.id) && "bg-brand-50/40 hover:bg-brand-50/60",
                      )}
                    >
                      {canEdit && <td className="py-2.5 pl-4 pr-3">{renderCheckbox(proposal)}</td>}
                      <td className={cn("py-2.5 pr-3", !canEdit && "pl-4", proposal.status === "descartado" ? "text-content-muted line-through" : "text-content-strong")}>
                        {proposal.text}
                      </td>
                      <td className="px-3 py-2.5"><DisciplineChip proposal={proposal} /></td>
                      <td className="px-3 py-2.5"><SourceInfo proposal={proposal} /></td>
                      <td className="px-3 py-2.5"><StatusBadge proposal={proposal} /></td>
                      <td className="py-1.5 pl-3 pr-3">
                        {canEdit
                          ? <CriterionActions proposal={proposal} {...actionProps} />
                          : <span className="block pr-1 text-right text-content-muted">{METHOD_LABELS[proposal.method]}</span>}
                      </td>
                    </tr>
                  ))}
                </Fragment>
              ))}
            </Fragment>
          ))}
        </tbody>
      </table>
    </div>
  );
}
