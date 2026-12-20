"use client";

import { ArrowLeft, ArrowRight, CheckCircle2, FileUp, Loader2, Save, Sparkles } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { Button, Card, EmptyState, PageSkeleton } from "@/shared/ui";
import type { ArrangePlanResult, ImportProposal, ImportWorkItem, ProjectDocumentUpload } from "@/types";

import { findWorkItemProblems, readsPdfWithModel, updateWorkItem } from "../lib/import-work-items";
import { ArrangementSummary } from "./ArrangementSummary";
import { ImportStepper } from "./ImportStepper";
import { ImportWorkItemsTable } from "./ImportWorkItemsTable";
import { ProjectStep } from "./ProjectStep";
import { StepCard } from "./StepCard";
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
    <div className="flex w-full flex-col gap-5 px-4 pb-4 pt-4 md:gap-6 md:px-6 md:py-6">
      <ImportStepper steps={IMPORT_STEPS} current={step} />
      {error && (
        <p role="alert" className="rounded-xl bg-red-50 px-4 py-3 text-base text-red-800 ring-1 ring-inset ring-red-600/15 md:text-sm">{error}</p>
      )}

      {step === 0 && <UploadStep isBusy={isBusy} onContinue={readDocuments} />}

      {proposal && step > 0 && step < DONE_STEP && readsPdfWithModel(proposal) && (
        <p role="status" className="flex gap-3 rounded-xl bg-amber-50/80 px-4 py-3 text-base text-amber-900 ring-1 ring-inset ring-amber-600/15 md:text-sm">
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
        <StepCard
          title="3. Revisa las partidas"
          description="Las de pago suman el 100 % de la obra. Los hitos y las actividades sin capítulo en el presupuesto quedan de control, sin peso. Una actividad por piso es una partida para todo ese piso."
        >
          <ImportWorkItemsTable
            items={workItems}
            onChange={(id, changes) => setWorkItems((current) => updateWorkItem(current, id, changes))}
          />
        </StepCard>
      )}

      {proposal && step === 3 && <WarningsStep warnings={proposal.warnings} problems={problems} />}

      {step === DONE_STEP && (
        <Card className="mx-auto flex w-full max-w-xl flex-col items-center gap-4 px-6 py-8 text-center">
          <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-600 ring-1 ring-inset ring-emerald-600/20">
            <CheckCircle2 className="h-7 w-7" aria-hidden />
          </span>
          <p className="text-lg font-semibold text-content-strong">
            {`Se guardaron ${workItems.length} partidas en el borrador.`}
          </p>
          <p className="text-base text-content-muted md:text-sm">
            {selection.canChangeProjectStatus
              ? "Actívalo para que reciba evidencias y aparezca su avance en el panel y el informe."
              : "Quien aprueba el plan de tu organización debe activarlo para que reciba evidencias."}
          </p>
          <div className="w-full text-left"><ArrangementSummary result={arrangement} error={arrangementError} /></div>
          <div className="flex w-full flex-col-reverse gap-2 sm:w-auto sm:flex-row">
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
        <div className="sticky bottom-[calc(var(--bottom-nav-height,4.5rem)-5rem-env(safe-area-inset-bottom))] z-10 -mx-4 mb-[calc(var(--bottom-nav-height,4.5rem)-6rem-env(safe-area-inset-bottom))] flex justify-between gap-3 border-t border-line/[0.08] bg-surface px-4 py-3 md:static md:bottom-auto md:mx-0 md:mb-0 md:border-0 md:bg-transparent md:p-0">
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
