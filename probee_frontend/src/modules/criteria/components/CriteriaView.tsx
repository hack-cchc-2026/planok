"use client";

import { AlertCircle, CheckCircle2, Filter, ListChecks } from "lucide-react";
import { useMemo, useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";
import type { CriteriaProposal } from "@/types";

import { useCriteriaProposals } from "../hooks";
import {
  canAccept,
  canDiscard,
  DEFAULT_PROPOSAL_FILTERS,
  filterProposals,
  listProposalLevels,
  type ProposalFilters,
} from "../lib";
import { CriteriaBulkBar } from "./CriteriaBulkBar";
import { CriteriaProposalsTable } from "./CriteriaProposalsTable";
import { CriteriaToolbar } from "./CriteriaToolbar";
import { EditCriterionModal } from "./EditCriterionModal";
import { GenerateQualityCriteriaButton } from "./GenerateQualityCriteriaButton";
import { ProposeCriteriaButton } from "./ProposeCriteriaButton";


export function CriteriaView() {
  const { user } = useSession();

  if (user && !hasPermission(user.permissions, "plan", "read")) {
    return (
      <EmptyState
        icon={ListChecks}
        title="Sin permiso para los criterios"
        message="Los criterios de revisión requieren el permiso «Plano: ver»."
      />
    );
  }

  return <CriteriaContent />;
}

function CriteriaContent() {
  const { user } = useSession();
  const dataSource = useDataSource();
  const { data: proposals, error, reload } = useCriteriaProposals();
  const [filters, setFilters] = useState<ProposalFilters>(DEFAULT_PROPOSAL_FILTERS);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [editing, setEditing] = useState<CriteriaProposal | null>(null);
  const [isBusy, setIsBusy] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const canEdit = hasPermission(user?.permissions, "plan", "write");
  const visible = useMemo(() => filterProposals(proposals ?? [], filters), [proposals, filters]);
  const levels = useMemo(() => listProposalLevels(proposals ?? []), [proposals]);

  if (error && !proposals)
    return <ErrorState message={error} onRetry={reload} />;

  if (!proposals)
    return <PageSkeleton />;

  const selected = visible.filter((proposal) => selectedIds.has(proposal.id));
  const pending = proposals.filter((proposal) => proposal.status === "propuesto").length;

  async function run(action: () => Promise<string>) {
    setIsBusy(true);
    setActionError(null);
    setNotice(null);

    try {
      setNotice(await action());
      setSelectedIds(new Set());
    } catch (caught) {
      setActionError(caught instanceof Error ? caught.message : "No se pudo guardar.");
    } finally {
      setIsBusy(false);
    }
  }

  function accept(ids: string[]) {
    void run(async () => {
      const result = await dataSource.acceptCriteriaProposals(ids);
      return result.proposals.length === 1
        ? "Se aceptó 1 criterio y quedó en su partida."
        : `Se aceptaron ${result.proposals.length} criterios y quedaron en sus partidas.`;
    });
  }

  function discard(ids: string[]) {
    void run(async () => {
      const result = await dataSource.discardCriteriaProposals(ids);
      return result.proposals.length === 1 ? "Se descartó 1 criterio." : `Se descartaron ${result.proposals.length} criterios.`;
    });
  }

  function toggle(id: string) {
    setSelectedIds((current) => {
      const next = new Set(current);
      if (next.has(id))
        next.delete(id);
      else
        next.add(id);
      return next;
    });
  }

  function toggleAll(ids: string[], select: boolean) {
    setSelectedIds((current) => {
      const next = new Set(current);
      for (const id of ids) {
        if (select)
          next.add(id);
        else
          next.delete(id);
      }
      return next;
    });
  }

  const actions = (
    <div className="flex w-full flex-col gap-2 sm:w-auto sm:flex-row [&>button]:w-full sm:[&>button]:w-auto">
      <GenerateQualityCriteriaButton />
      <ProposeCriteriaButton variant="primary" showReviewLink={false} />
    </div>
  );

  return (
    <div className="flex w-full flex-col gap-4 px-4 py-4 md:px-6 md:py-6">
      {proposals.length === 0
        ? (
            <div className="flex flex-col gap-4">
              {canEdit && <div className="flex justify-end">{actions}</div>}
              <EmptyState
                icon={ListChecks}
                title="Aún no hay criterios propuestos"
                message={canEdit
                  ? "Agrega las capas eléctrica, sanitaria o de estructura a una lámina del plano y usa «Proponer criterios»."
                  : "Cuando se propongan criterios desde las especialidades, aparecerán aquí."}
              />
            </div>
          )
        : (
            <>
              <CriteriaToolbar
                filters={filters}
                levels={levels}
                hasProjectWide={proposals.some((proposal) => proposal.level === null)}
                summary={`${visible.length} de ${proposals.length} criterios · ${pending} por revisar`}
                action={canEdit ? actions : null}
                onChange={setFilters}
              />
              {canEdit && (
                <CriteriaBulkBar
                  count={selected.length}
                  isBusy={isBusy}
                  canAcceptAny={selected.some(canAccept)}
                  canDiscardAny={selected.some(canDiscard)}
                  onAccept={() => accept(selected.filter(canAccept).map((proposal) => proposal.id))}
                  onDiscard={() => discard(selected.filter(canDiscard).map((proposal) => proposal.id))}
                />
              )}
              {notice && (
                <p role="status" className="flex items-center gap-2 rounded-xl border border-emerald-600/20 bg-emerald-500/10 px-4 py-3 text-sm font-medium text-emerald-800 dark:text-emerald-300">
                  <CheckCircle2 className="h-4 w-4 shrink-0" aria-hidden />
                  {notice}
                </p>
              )}
              {actionError && (
                <p role="alert" className="flex items-center gap-2 rounded-xl border border-red-600/20 bg-red-500/10 px-4 py-3 text-sm font-medium text-red-800 dark:text-red-300">
                  <AlertCircle className="h-4 w-4 shrink-0" aria-hidden />
                  {actionError}
                </p>
              )}
              {visible.length === 0
                ? (
                    <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-line/20 px-4 py-10 text-center">
                      <Filter className="h-5 w-5 text-content-muted" aria-hidden />
                      <p className="text-sm text-content-muted">No hay criterios con estos filtros.</p>
                    </div>
                  )
                : (
                    <CriteriaProposalsTable
                      proposals={visible}
                      canEdit={canEdit}
                      selectedIds={selectedIds}
                      isBusy={isBusy}
                      onToggle={toggle}
                      onToggleAll={toggleAll}
                      onAccept={accept}
                      onDiscard={discard}
                      onEdit={setEditing}
                    />
                  )}
            </>
          )}
      <EditCriterionModal
        proposal={editing}
        onClose={() => setEditing(null)}
        onSave={async (proposal, text) => {
          await dataSource.updateCriteriaProposal(proposal.id, text);
          setNotice("Criterio editado. Acéptalo para agregarlo a la partida.");
        }}
      />
    </div>
  );
}
