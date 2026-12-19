"use client";

import { Info, Loader2 } from "lucide-react";
import { useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { Button, StatusChip } from "@/shared/ui";
import type { Evidence, Result, WorkItem, WorkItemStatus, Zone } from "@/types";

import { useAuditPhotos } from "../hooks";
import {
  canSubmitEvidence,
  resolveCriteriaForResult,
  toggleCriterion,
} from "../lib";
import { CommentField } from "./CommentField";
import { CriteriaChecklist } from "./CriteriaChecklist";
import { PhotoCapture } from "./PhotoCapture";
import { ResultSelector } from "./ResultSelector";

interface AuditFormProps {
  workItem: WorkItem;
  zone: Zone | undefined;
  status: WorkItemStatus;
  onChangeWorkItem: () => void;
  onSaved: (evidence: Evidence) => void;
}

export function AuditForm({ workItem, zone, status, onChangeWorkItem, onSaved }: AuditFormProps) {
  const dataSource = useDataSource();
  const { photos, isPreparing, error: photoError, addFiles, removePhoto } = useAuditPhotos();
  const [result, setResult] = useState<Result | null>(null);
  const [criteriaMet, setCriteriaMet] = useState<string[]>([]);
  const [comment, setComment] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  const canSubmit = canSubmitEvidence({
    photoCount: photos.length,
    result,
    isBusy: isSaving || isPreparing,
  });

  function handleResultChange(nextResult: Result) {
    setResult(nextResult);
    setCriteriaMet((current) =>
      resolveCriteriaForResult(nextResult, workItem.criteria, current),
    );
  }

  async function handleSubmit() {
    if (!result || !canSubmit)
      return;

    setIsSaving(true);
    setSaveError(null);

    try {
      const evidence = await dataSource.createEvidence({
        workItemId: workItem.id,
        result,
        criteriaMet,
        comment: comment.trim(),
        photos,
      });

      onSaved(evidence);
    } catch (caughtError) {
      setSaveError(
        caughtError instanceof Error ? caughtError.message : "No se pudo guardar la evidencia.",
      );
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-2 rounded-2xl border border-line/10 bg-surface p-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex min-w-0 flex-col">
            <h2 className="text-lg font-semibold text-content-strong">{workItem.name}</h2>
            <p className="text-sm text-content-muted">{`${workItem.id} · ${zone?.name ?? "Sin recinto"}`}</p>
          </div>
          <StatusChip status={status} />
        </div>
        <Button variant="ghost" size="sm" className="w-fit" onClick={onChangeWorkItem}>
          Cambiar partida
        </Button>
        {status === "cumplida" && (
          <p className="flex items-start gap-2 rounded-xl bg-brand-50 p-3 text-base text-brand-700 md:text-sm">
            <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
            Esta partida ya está cumplida. Puedes registrar otra evidencia igualmente.
          </p>
        )}
      </header>
      <PhotoCapture
        photos={photos}
        isPreparing={isPreparing}
        error={photoError}
        onAddFiles={addFiles}
        onRemove={removePhoto}
      />
      <ResultSelector value={result} onChange={handleResultChange} />
      <CriteriaChecklist
        criteria={workItem.criteria}
        criteriaMet={criteriaMet}
        onToggle={(criterion) => setCriteriaMet((current) => toggleCriterion(current, criterion))}
      />
      <CommentField value={comment} onChange={setComment} />
      <div className="sticky bottom-[calc(3.5rem+env(safe-area-inset-bottom))] -mx-4 flex flex-col gap-2 border-t border-line/10 bg-surface/95 px-4 py-3 backdrop-blur md:bottom-0 md:mx-0 md:rounded-2xl md:border">
        {saveError && (
          <p role="alert" className="text-base text-red-700 md:text-sm">
            {saveError}
          </p>
        )}
        <Button disabled={!canSubmit} onClick={handleSubmit}>
          {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
          {isSaving ? "Guardando…" : "Guardar evidencia"}
        </Button>
      </div>
    </div>
  );
}
