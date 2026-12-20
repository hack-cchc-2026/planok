"use client";

import { ListChecks } from "lucide-react";
import { useMemo, useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { cn } from "@/shared/lib/utils";
import { formatLevel } from "@/shared/lib/work-item-filters";
import { Button, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";
import type { CriteriaProposal, CriteriaProposalStatus, CriterionDiscipline } from "@/types";

import { useCriteriaProposals } from "../hooks";
import {
  ALL,
  canAccept,
  canDiscard,
  DEFAULT_PROPOSAL_FILTERS,
  DISCIPLINE_LABELS,
  filterProposals,
  listProposalLevels,
  STATUS_LABELS,
  type ProposalFilters,
} from "../lib";
import { CriteriaProposalsTable } from "./CriteriaProposalsTable";
import { EditCriterionModal } from "./EditCriterionModal";
import { GenerateQualityCriteriaButton } from "./GenerateQualityCriteriaButton";
import { ProposeCriteriaButton } from "./ProposeCriteriaButton";

const SELECT = "h-10 min-w-40 rounded-lg border border-line/20 bg-surface px-2 text-sm text-content-strong";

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

  return (
    <div className="mx-auto flex w-full max-w-[1100px] flex-col gap-5 p-4 md:p-8">
      <PageHeader
        title="Criterios propuestos"
        description="Criterios de revisión leídos de las especialidades (eléctrica, sanitaria y estructura), los planos de referencia y la memoria. Se agregan a partidas que ya existen: no crean partidas ni cambian pesos. «Criterios de calidad con IA» no necesita planos."
        action={canEdit ? (
          <div className="flex flex-wrap gap-2">
            <GenerateQualityCriteriaButton />
            <ProposeCriteriaButton variant="primary" showReviewLink={false} />
          </div>
        ) : null}
      />

      {proposals.length === 0
        ? (
            <EmptyState
              icon={ListChecks}
              title="Aún no hay criterios propuestos"
              message={canEdit
                ? "Agrega las capas eléctrica, sanitaria o de estructura a una lámina del plano y usa «Proponer criterios»."
                : "Cuando se propongan criterios desde las especialidades, aparecerán aquí."}
            />
          )
        : (
            <>
              <div className="flex flex-wrap items-end gap-3">
                <div className="flex flex-col gap-1">
                  <label htmlFor="criteria-filter-level" className="text-sm text-content-muted">Piso</label>
                  <select
                    id="criteria-filter-level"
                    value={filters.level}
                    onChange={(event) => setFilters((current) => ({ ...current, level: event.target.value }))}
                    className={SELECT}
                  >
                    <option value={ALL}>Todos</option>
                    {levels.map((level) => <option key={level} value={String(level)}>{formatLevel(level)}</option>)}
                    {proposals.some((proposal) => proposal.level === null) && <option value="null">Todo el proyecto</option>}
                  </select>
                </div>
                <div className="flex flex-col gap-1">
                  <label htmlFor="criteria-filter-discipline" className="text-sm text-content-muted">Disciplina</label>
                  <select
                    id="criteria-filter-discipline"
                    value={filters.discipline}
                    onChange={(event) => setFilters((current) => ({ ...current, discipline: event.target.value as CriterionDiscipline | typeof ALL }))}
                    className={SELECT}
                  >
                    <option value={ALL}>Todas</option>
                    {Object.entries(DISCIPLINE_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                  </select>
                </div>
                <div className="flex flex-col gap-1">
                  <label htmlFor="criteria-filter-status" className="text-sm text-content-muted">Estado</label>
                  <select
                    id="criteria-filter-status"
                    value={filters.status}
                    onChange={(event) => setFilters((current) => ({ ...current, status: event.target.value as CriteriaProposalStatus | typeof ALL }))}
                    className={SELECT}
                  >
                    <option value={ALL}>Todos</option>
                    {Object.entries(STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                  </select>
                </div>
                <p className="ml-auto text-sm text-content-muted" aria-live="polite">
                  {`${visible.length} de ${proposals.length} criterios · ${pending} por revisar`}
                </p>
              </div>

              {canEdit && (
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-3 rounded-xl border border-line/10 bg-surface px-4 py-2",
                    selected.length === 0 && "text-content-muted",
                  )}
                >
                  <span className="text-sm font-semibold">
                    {selected.length === 0 ? "Selecciona criterios para revisarlos en lote" : `${selected.length} seleccionados`}
                  </span>
                  <div className="ml-auto flex gap-2">
                    <Button
                      size="sm"
                      disabled={isBusy || !selected.some(canAccept)}
                      onClick={() => accept(selected.filter(canAccept).map((proposal) => proposal.id))}
                    >
                      Aceptar seleccionados
                    </Button>
                    <Button
                      variant="secondary"
                      size="sm"
                      disabled={isBusy || !selected.some(canDiscard)}
                      onClick={() => discard(selected.filter(canDiscard).map((proposal) => proposal.id))}
                    >
                      Descartar seleccionados
                    </Button>
                  </div>
                </div>
              )}

              {notice && <p role="status" className="text-sm font-semibold text-emerald-700">{notice}</p>}
              {actionError && <p role="alert" className="text-sm font-semibold text-red-700">{actionError}</p>}

              {visible.length === 0
                ? <p className="rounded-xl border border-dashed border-line/20 p-4 text-sm text-content-muted">No hay criterios con estos filtros.</p>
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
