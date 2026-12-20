"use client";

import { Check, Pencil, X } from "lucide-react";
import { Fragment } from "react";

import { cn } from "@/shared/lib/utils";
import { formatLevel } from "@/shared/lib/work-item-filters";
import { Button } from "@/shared/ui";
import type { CriteriaProposal, CriteriaProposalStatus } from "@/types";

import { canAccept, canDiscard, DISCIPLINE_LABELS, groupProposals, METHOD_LABELS, STATUS_LABELS } from "../lib";

const STATUS_STYLES: Record<CriteriaProposalStatus, string> = {
  propuesto: "bg-amber-50 text-amber-800 ring-amber-600/20",
  aceptado: "bg-emerald-50 text-emerald-800 ring-emerald-600/20",
  descartado: "bg-slate-100 text-slate-600 ring-slate-500/20",
};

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
  const selectable = proposals.filter((proposal) => canAccept(proposal) || canDiscard(proposal)).map((proposal) => proposal.id);
  const allSelected = selectable.length > 0 && selectable.every((id) => selectedIds.has(id));
  const columns = canEdit ? 6 : 5;

  return (
    <div className="overflow-x-auto rounded-2xl border border-line/10 bg-surface">
      <table className="w-full min-w-[760px] border-collapse text-sm">
        <thead>
          <tr className="border-b border-line/10 text-left text-xs uppercase tracking-wide text-content-muted">
            {canEdit && (
              <th className="w-10 px-3 py-2">
                <input
                  type="checkbox"
                  aria-label="Seleccionar todos los criterios visibles"
                  checked={allSelected}
                  disabled={selectable.length === 0}
                  onChange={() => onToggleAll(selectable, !allSelected)}
                  className="h-4 w-4"
                />
              </th>
            )}
            <th className="px-3 py-2">Criterio</th>
            <th className="px-3 py-2">Disciplina</th>
            <th className="px-3 py-2">Origen</th>
            <th className="px-3 py-2">Estado</th>
            <th className="px-3 py-2 text-right">{canEdit ? "Acciones" : "Método"}</th>
          </tr>
        </thead>
        <tbody>
          {groupProposals(proposals).map((group) => (
            <Fragment key={String(group.level)}>
              <tr className="bg-canvas">
                <th colSpan={columns} scope="colgroup" className="px-3 py-2 text-left text-sm font-semibold text-content-strong">
                  {group.level === null ? "Todo el proyecto" : formatLevel(group.level)}
                </th>
              </tr>
              {group.workItems.map((workItem) => (
                <Fragment key={workItem.workItemId}>
                  <tr className="border-t border-line/10">
                    <th colSpan={columns} scope="rowgroup" className="px-3 pb-1 pt-3 text-left text-xs font-semibold text-content-muted">
                      {`${workItem.edtCode ?? workItem.workItemId} · ${workItem.workItemName}`}
                    </th>
                  </tr>
                  {workItem.proposals.map((proposal) => (
                    <tr key={proposal.id} className="align-top">
                      {canEdit && (
                        <td className="px-3 py-2">
                          {(canAccept(proposal) || canDiscard(proposal)) && (
                            <input
                              type="checkbox"
                              aria-label={`Seleccionar «${proposal.text}»`}
                              checked={selectedIds.has(proposal.id)}
                              onChange={() => onToggle(proposal.id)}
                              className="h-4 w-4"
                            />
                          )}
                        </td>
                      )}
                      <td className={cn("px-3 py-2", proposal.status === "descartado" ? "text-content-muted line-through" : "text-content-strong")}>
                        {proposal.text}
                      </td>
                      <td className="whitespace-nowrap px-3 py-2 text-content">{DISCIPLINE_LABELS[proposal.discipline]}</td>
                      <td className="px-3 py-2 text-content">
                        <span className="whitespace-nowrap">{proposal.sourceRef}</span>
                        <span className="block text-xs text-content-muted">{METHOD_LABELS[proposal.method]}</span>
                      </td>
                      <td className="px-3 py-2">
                        <span className={cn("inline-flex rounded-full px-2 py-0.5 text-xs font-semibold ring-1 ring-inset", STATUS_STYLES[proposal.status])}>
                          {STATUS_LABELS[proposal.status]}
                        </span>
                      </td>
                      <td className="px-3 py-2">
                        {canEdit
                          ? (
                              <div className="flex justify-end gap-1">
                                {canAccept(proposal) && (
                                  <Button variant="ghost" size="sm" disabled={isBusy} aria-label={`Aceptar «${proposal.text}»`} onClick={() => onAccept([proposal.id])}>
                                    <Check className="h-4 w-4 text-emerald-700" aria-hidden />
                                  </Button>
                                )}
                                {proposal.status === "propuesto" && (
                                  <Button variant="ghost" size="sm" disabled={isBusy} aria-label={`Editar «${proposal.text}»`} onClick={() => onEdit(proposal)}>
                                    <Pencil className="h-4 w-4" aria-hidden />
                                  </Button>
                                )}
                                {canDiscard(proposal) && (
                                  <Button variant="ghost" size="sm" disabled={isBusy} aria-label={`Descartar «${proposal.text}»`} onClick={() => onDiscard([proposal.id])}>
                                    <X className="h-4 w-4 text-red-700" aria-hidden />
                                  </Button>
                                )}
                              </div>
                            )
                          : <span className="block text-right text-content-muted">{METHOD_LABELS[proposal.method]}</span>}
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
