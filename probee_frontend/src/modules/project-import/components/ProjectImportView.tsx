"use client";

import { ArrowLeft, ArrowRight, CheckCircle2, FileUp, Loader2, Save, Sparkles } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { cn } from "@/shared/lib/utils";
import { Button, Card, EmptyState, PageHeader, PageSkeleton } from "@/shared/ui";
import type { ArrangePlanResult, ImportProposal, ImportWorkItem, ProjectDocumentUpload } from "@/types";

import { findWorkItemProblems, readsPdfWithModel, updateWorkItem } from "../lib/import-work-items";
import { ImportWorkItemsTable } from "./ImportWorkItemsTable";
import { ArrangementSummary } from "./ArrangementSummary";
import { ProjectStep } from "./ProjectStep";
import { UploadStep } from "./UploadStep";
import { WarningsStep } from "./WarningsStep";

export const IMPORT_STEPS = ["Documentos", "Proyecto y contrato", "Partidas", "Advertencias"] as const;
const DONE_STEP = IMPORT_STEPS.length;

function errorMessage(caughtError: unknown, fallback: string): string {
  return caughtError instanceof Error ? caughtError.message : fallback;
}

export function ProjectImportView() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const dataSource = useDataSource();
  const selection = useProjectSelectionContext();
  const projectId = searchParams.get("project");
  const [step, setStep] = useState(0);
  const [proposal, setProposal] = useState<ImportProposal | null>(null);
  const [workItems, setWorkItems] = useState<ImportWorkItem[]>([]);
  const [isBusy, setIsBusy] = useState(false);
  const [arrangement, setArrangement] = useState<ArrangePlanResult | null>(null);
  const [arrangementError, setArrangementError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Cada paso empieza arriba: la tabla de partidas es larga.
  useEffect(() => {
    window.scrollTo?.({ top: 0 });
    document.querySelector("main")?.scrollTo?.({ top: 0 });
  }, [step]);

  if (!selection)
    return null;

  if (!selection.hasLoaded)
    return <PageSkeleton />;

  const project = selection.projects.find(({ id }) => id === projectId);

  if (!project || !selection.canCreateProject || project.status !== "borrador") {
    return (
      <div className="p-4 md:p-8">
        <EmptyState
          icon={FileUp}
          title="No se pueden cargar documentos"
          message="Elige un proyecto en borrador desde Proyectos. Cargar documentos requiere permiso para editar el plan."
        />
      </div>
    );
  }

  const problems = findWorkItemProblems(workItems);
  const targetId = project.id;

  async function readDocuments(uploads: ProjectDocumentUpload[]) {
    setIsBusy(true);
    setError(null);

    try {
      if (uploads.length > 0)
        await dataSource.uploadProjectDocuments(targetId, uploads);

      const nextProposal = await dataSource.getImportProposal(targetId);

      if (nextProposal.workItems.length === 0)
        throw new Error("No se encontraron actividades: sube la Carta Gantt en Excel.");

      setProposal({ ...nextProposal, project: { ...nextProposal.project, name: nextProposal.project.name ?? project?.name ?? null } });
      setWorkItems(nextProposal.workItems);
      setStep(1);
    }
    catch (caughtError) {
      setError(errorMessage(caughtError, "No se pudieron leer los documentos."));
    }
    finally {
      setIsBusy(false);
    }
  }

  async function apply() {
    if (!proposal || problems.length > 0)
      return;

    setIsBusy(true);
    setError(null);

    try {
      await dataSource.applyImport(targetId, { project: proposal.project, workItems });
      selection?.reload();
      await arrangePlan();
      setStep(DONE_STEP);
    }
    catch (caughtError) {
      setError(errorMessage(caughtError, "No se pudo guardar la propuesta."));
    }
    finally {
      setIsBusy(false);
    }
  }

  // Las partidas ya están guardadas: si ubicarlas en el plano falla, se avisa y se sigue.
  async function arrangePlan() {
    setArrangement(null);
    setArrangementError(null);

    try {
      setArrangement(await dataSource.arrangePlanAfterImport(targetId));
    }
    catch (caughtError) {
      setArrangementError(errorMessage(caughtError, "No se pudieron ubicar las partidas en el plano."));
    }
  }

  async function activate() {
    setIsBusy(true);
    setError(null);

    try {
      await selection?.updateProject(targetId, { status: "activo" });
      selection?.selectProject(targetId);
      router.push("/dashboard");
    }
    catch (caughtError) {
      setError(errorMessage(caughtError, "No se pudo activar el proyecto."));
      setIsBusy(false);
    }
  }

  return (
    <div className="flex flex-col gap-6 p-4 md:p-8">
      <PageHeader
        title={`Cargar documentos: ${project.name}`}
        description="Sube la ficha, el presupuesto y la Carta Gantt. Probee propone las partidas con su peso y sus fechas; las revisas y las guardas en el borrador."
      />

      <ol className="flex flex-wrap gap-2" aria-label="Pasos">
        {IMPORT_STEPS.map((label, index) => (
          <li
            key={label}
            aria-current={index === step ? "step" : undefined}
            className={cn(
              "rounded-full px-3 py-1 text-sm",
              index === step ? "bg-brand-600 text-white" : index < step ? "bg-brand-600/10 text-brand-700" : "bg-canvas text-content-muted",
            )}
          >
            {`${index + 1}. ${label}`}
          </li>
        ))}
      </ol>

      {error && (
        <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
      )}

      {step === 0 && <UploadStep isBusy={isBusy} onContinue={readDocuments} />}

      {proposal && step > 0 && step < DONE_STEP && readsPdfWithModel(proposal) && (
        <p role="status" className="flex gap-2 rounded-xl bg-amber-50 px-3 py-2 text-sm text-amber-900">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
          <span>
            {"El asistente transcribió el presupuesto o la Gantt desde un PDF: esos datos van marcados «Asistente» con su página. Revísalos contra el documento antes de aplicar."}
            {proposal.warnings.length > 0 && (
              <strong className="font-semibold">{` ${proposal.warnings.length === 1 ? "Hay 1 advertencia" : `Hay ${proposal.warnings.length} advertencias`} en el paso 4.`}</strong>
            )}
          </span>
        </p>
      )}

      {proposal && step === 1 && (
        <ProjectStep
          project={proposal.project}
          sources={proposal.sources}
          modelFields={proposal.modelFields}
          budget={proposal.budget}
          onChange={(nextProject) => setProposal({ ...proposal, project: nextProject })}
        />
      )}

      {step === 2 && (
        <Card className="flex flex-col gap-4 p-5">
          <div className="flex flex-col gap-1">
            <h2 className="text-lg font-semibold text-content-strong">3. Revisa las partidas</h2>
            <p className="text-sm text-content-muted">
              Las de pago suman el 100 % de la obra. Los hitos y las actividades sin capítulo en el presupuesto quedan de control,
              sin peso. Una actividad por piso es una partida para todo ese piso.
            </p>
          </div>
          <ImportWorkItemsTable
            items={workItems}
            onChange={(id, changes) => setWorkItems((current) => updateWorkItem(current, id, changes))}
          />
        </Card>
      )}

      {proposal && step === 3 && <WarningsStep warnings={proposal.warnings} problems={problems} />}

      {step === DONE_STEP && (
        <Card className="flex flex-col items-start gap-3 p-5">
          <p className="flex items-center gap-2 text-lg font-semibold text-content-strong">
            <CheckCircle2 className="h-6 w-6 text-emerald-600" aria-hidden />
            {`Se guardaron ${workItems.length} partidas en el borrador.`}
          </p>
          <p className="text-sm text-content-muted">
            {selection.canChangeProjectStatus
              ? "Actívalo para que reciba evidencias y aparezca su avance en el panel y el informe."
              : "Quien aprueba el plan de tu organización debe activarlo para que reciba evidencias."}
          </p>
          <ArrangementSummary result={arrangement} error={arrangementError} />
          <div className="flex flex-wrap gap-2">
            <Button variant="secondary" onClick={() => router.push("/plan")}>Revisar en el plano</Button>
            {selection.canChangeProjectStatus && (
              <Button disabled={isBusy} onClick={activate}>
                {isBusy && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
                Activar proyecto
              </Button>
            )}
            <Button variant="secondary" onClick={() => router.push("/projects")}>Volver a proyectos</Button>
          </div>
        </Card>
      )}

      {step > 0 && step < DONE_STEP && (
        <div className="flex flex-wrap justify-between gap-3">
          <Button variant="secondary" disabled={isBusy} onClick={() => setStep(step - 1)}>
            <ArrowLeft className="h-5 w-5" aria-hidden />
            Atrás
          </Button>
          {step < 3
            ? (
                <Button onClick={() => setStep(step + 1)}>
                  Siguiente
                  <ArrowRight className="h-5 w-5" aria-hidden />
                </Button>
              )
            : (
                <Button disabled={isBusy || problems.length > 0} onClick={apply}>
                  {isBusy ? <Loader2 className="h-5 w-5 animate-spin" aria-hidden /> : <Save className="h-5 w-5" aria-hidden />}
                  Guardar en el borrador
                </Button>
              )}
        </div>
      )}
    </div>
  );
}
