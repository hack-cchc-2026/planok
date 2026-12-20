import type { ReactNode } from "react";
import { formatLevel } from "@/shared/lib/work-item-filters";
import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { CriteriaProposalStatus, CriterionDiscipline } from "@/types";
import { ALL, DISCIPLINE_LABELS, STATUS_LABELS, type ProposalFilters } from "../lib";

const PILL_SELECT = "h-11 sm:h-10 w-full appearance-none rounded-full border border-line/15 bg-surface pl-3 pr-8 text-sm sm:pl-4 sm:pr-9 font-medium text-content-strong transition-colors hover:border-line/30 focus-visible:outline-2 focus-visible:outline-accent sm:w-auto sm:min-w-40";

interface PillSelectProps {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  children: ReactNode;
}

function PillSelect({ id, label, value, onChange, children }: PillSelectProps) {
  return (
    <div className="flex min-w-0 flex-1 flex-col gap-1 sm:flex-none">
      <label htmlFor={id} className="px-1 text-sm text-content-muted">{label}</label>
      <div className="relative">
        <select id={id} value={value} onChange={(event) => onChange(event.target.value)} className={PILL_SELECT}>
          {children}
        </select>
        <ChevronUpDownIcon className="pointer-events-none absolute right-2.5 top-1/2 h-4 w-4 sm:right-3 -translate-y-1/2 text-content-muted" aria-hidden />
      </div>
    </div>
  );
}

interface CriteriaToolbarProps {
  filters: ProposalFilters;
  levels: number[];
  hasProjectWide: boolean;
  summary: string;
  action: ReactNode;
  onChange: (filters: ProposalFilters) => void;
}

export function CriteriaToolbar({ filters, levels, hasProjectWide, summary, action, onChange }: CriteriaToolbarProps) {
  return (
    <header className="flex flex-col gap-3 lg:flex-row lg:items-end">
      <div className="grid grid-cols-3 gap-2 sm:flex sm:flex-wrap sm:items-end">
        <PillSelect
          id="criteria-filter-level"
          label="Piso"
          value={filters.level}
          onChange={(level) => onChange({ ...filters, level })}
        >
          <option value={ALL}>Todos</option>
          {levels.map((level) => <option key={level} value={String(level)}>{formatLevel(level)}</option>)}
          {hasProjectWide && <option value="null">Todo el proyecto</option>}
        </PillSelect>
        <PillSelect
          id="criteria-filter-discipline"
          label="Disciplina"
          value={filters.discipline}
          onChange={(discipline) => onChange({ ...filters, discipline: discipline as CriterionDiscipline | typeof ALL })}
        >
          <option value={ALL}>Todas</option>
          {Object.entries(DISCIPLINE_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </PillSelect>
        <PillSelect
          id="criteria-filter-status"
          label="Estado"
          value={filters.status}
          onChange={(status) => onChange({ ...filters, status: status as CriteriaProposalStatus | typeof ALL })}
        >
          <option value={ALL}>Todos</option>
          {Object.entries(STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </PillSelect>
      </div>
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center lg:ml-auto">
        <p className="self-start whitespace-nowrap rounded-full bg-content-strong/5 px-3 py-2 text-sm text-content-muted sm:self-auto" aria-live="polite">
          {summary}
        </p>
        {action && <div className="sm:ml-auto lg:ml-0 [&>*]:w-full sm:[&>*]:w-auto">{action}</div>}
      </div>
    </header>
  );
}
