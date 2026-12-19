import type { CriteriaProposal } from "@/types";

export interface WorkItemProposals {
  workItemId: string;
  workItemName: string;
  edtCode: string | null;
  proposals: CriteriaProposal[];
}

export interface LevelProposals {
  level: number | null;
  workItems: WorkItemProposals[];
}

/** Agrupa por piso (los sin piso al final) y, dentro, por partida, manteniendo el orden del servidor. */
export function groupProposals(proposals: CriteriaProposal[]): LevelProposals[] {
  const levels = new Map<number | null, Map<string, WorkItemProposals>>();

  for (const proposal of proposals) {
    const byWorkItem = levels.get(proposal.level) ?? new Map<string, WorkItemProposals>();
    levels.set(proposal.level, byWorkItem);
    const group = byWorkItem.get(proposal.workItemId) ?? {
      workItemId: proposal.workItemId,
      workItemName: proposal.workItemName,
      edtCode: proposal.edtCode,
      proposals: [],
    };
    byWorkItem.set(proposal.workItemId, group);
    group.proposals.push(proposal);
  }

  return [...levels.entries()]
    .sort(([first], [second]) => (first ?? Number.POSITIVE_INFINITY) - (second ?? Number.POSITIVE_INFINITY))
    .map(([level, byWorkItem]) => ({ level, workItems: [...byWorkItem.values()] }));
}

export function listProposalLevels(proposals: CriteriaProposal[]): number[] {
  return [...new Set(proposals.flatMap((proposal) => (proposal.level === null ? [] : [proposal.level])))].sort((a, b) => a - b);
}
