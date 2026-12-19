import { FolderOpen } from "lucide-react";

import { Card, EmptyState } from "@/shared/ui";

export function NoProjectsState() {
  return (
    <div className="p-4 md:p-8">
      <Card className="mx-auto mt-6 max-w-md">
        <EmptyState
          icon={FolderOpen}
          title="Todavía no hay proyectos"
          message="Tu organización aún no tiene proyectos. Pide a quien la administra que cree uno o cargue el proyecto de ejemplo."
        />
      </Card>
    </div>
  );
}
