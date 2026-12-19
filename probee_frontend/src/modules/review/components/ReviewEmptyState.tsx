import { ClipboardCheck, SearchX } from "lucide-react";
import { EmptyState } from "@/shared/ui";
import type { EvidenceStatus } from "@/types";

interface ReviewEmptyStateProps {
  status: EvidenceStatus;
  hasActiveSearch: boolean;
}

export function ReviewEmptyState({ status, hasActiveSearch }: ReviewEmptyStateProps) {
  if (hasActiveSearch) {
    return (
      <EmptyState
        icon={SearchX}
        title="No hay evidencias"
        message="Ninguna evidencia coincide con la búsqueda o los filtros."
      />
    );
  }

  if (status === "pendiente") {
    return (
      <EmptyState
        icon={ClipboardCheck}
        title="No hay evidencias por revisar"
        message="Cuando un auditor registre evidencia, la verás aquí."
      />
    );
  }

  return (
    <EmptyState
      icon={ClipboardCheck}
      title="No hay evidencias en este estado"
      message="Cambia el filtro para ver otras evidencias."
    />
  );
}
