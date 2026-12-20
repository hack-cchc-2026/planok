import type { CriteriaProposal, CriteriaProposalStatus, CriterionDiscipline } from "@/types";

export const ALL = "todos";

export interface ProposalFilters {
  level: string;
  discipline: CriterionDiscipline | typeof ALL;
  status: CriteriaProposalStatus | typeof ALL;
}

export const DEFAULT_PROPOSAL_FILTERS: ProposalFilters = { level: ALL, discipline: ALL, status: "propuesto" };

export function filterProposals(proposals: CriteriaProposal[], filters: ProposalFilters): CriteriaProposal[] {
  return proposals.filter((proposal) =>
    (filters.level === ALL || String(proposal.level) === filters.level)
    && (filters.discipline === ALL || proposal.discipline === filters.discipline)
    && (filters.status === ALL || proposal.status === filters.status));
}

/** Se pueden aceptar los propuestos y los descartados; descartar, solo los propuestos. */
export function canAccept(proposal: CriteriaProposal): boolean {
  return proposal.status !== "aceptado";
}

export function canDiscard(proposal: CriteriaProposal): boolean {
  return proposal.status === "propuesto";
}
