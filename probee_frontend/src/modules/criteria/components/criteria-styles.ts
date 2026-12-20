import type { CriteriaProposalStatus, CriterionDiscipline } from "@/types";

export const STATUS_STYLES: Record<CriteriaProposalStatus, string> = {
  propuesto: "bg-amber-50 text-amber-800 ring-amber-600/20",
  aceptado: "bg-emerald-50 text-emerald-800 ring-emerald-600/20",
  descartado: "bg-slate-100 text-slate-600 ring-slate-500/20",
};

export const DISCIPLINE_COLORS: Record<CriterionDiscipline, string> = {
  electrica: "#f59e0b",
  sanitaria: "#0ea5e9",
  estructura: "#64748b",
  arquitectura: "#f26b1d",
  otra: "#a855f7",
};

export const ICON_ACTION_CLASS
  = "flex h-11 w-11 items-center justify-center rounded-lg text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.06] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-40 md:h-9 md:w-9";
