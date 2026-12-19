import { FolderOpen, Plus } from "lucide-react";

import { Button, Card, EmptyState } from "@/shared/ui";

interface NoProjectsStateProps {
  onCreateProject?: () => void;
}

export function NoProjectsState({ onCreateProject }: NoProjectsStateProps) {
  return (
    <div className="p-4 md:p-8">
      <Card className="mx-auto mt-6 max-w-md">
        <EmptyState
          icon={FolderOpen}
          title="Todavía no hay proyectos"
          message={onCreateProject
            ? "Tu organización aún no tiene proyectos. Crea el primero para cargar sus recintos y partidas."
            : "Tu organización aún no tiene proyectos. Pide a quien la administra que cree uno o cargue el proyecto de ejemplo."}
        />

        {onCreateProject && (
          <div className="flex justify-center pb-8">
            <Button onClick={onCreateProject}>
              <Plus className="h-4 w-4" aria-hidden />
              Nuevo proyecto
            </Button>
          </div>
        )}
      </Card>
    </div>
  );
}
