"use client";

import { Info, Loader2 } from "lucide-react";
import Link from "next/link";
import { useRef, useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { Button, Modal, StatusChip } from "@/shared/ui";
import type { Evidence, Result, WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

import { useAuditPhotos } from "../hooks";
import {
  canSubmitEvidence,
  parseProgressPct,
  resolveCriteriaForResult,
  toggleCriterion,
} from "../lib";
import { AuditConfirmationBody } from "./AuditConfirmationBody";
import { CommentField } from "./CommentField";
import { CriteriaChecklist } from "./CriteriaChecklist";
import { PhotoCapture } from "./PhotoCapture";
import { ProgressField } from "./ProgressField";
import { ResultSelector } from "./ResultSelector";

interface AuditModalContentProps {
  isOpen: boolean;
  workItem: WorkItem;
  zone: Zone | undefined;
  status: WorkItemStatus;
  statusNotes?: readonly WorkItemStatusNote[];
  /** El proyecto paga por avance parcial: se pide el % que se ve ejecutado. */
  asksProgress?: boolean;
  onClose: () => void;
}

interface AuditModalProps extends Omit<AuditModalContentProps, "isOpen" | "workItem"> {
  workItem: WorkItem | null;
}

function AuditModalContent({ isOpen, workItem, zone, status, statusNotes, asksProgress = false, onClose }: AuditModalContentProps) {
  const dataSource = useDataSource();
  const { photos, isPreparing, error: photoError, addFiles, removePhoto } = useAuditPhotos();
  const [result, setResult] = useState<Result | null>(null);
  const [criteriaMet, setCriteriaMet] = useState<string[]>([]);
  const [comment, setComment] = useState("");
  const [progressPct, setProgressPct] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [savedEvidence, setSavedEvidence] = useState<Evidence | null>(null);

  const canSubmit = canSubmitEvidence({
    photoCount: photos.length,
    result,
    isBusy: isSaving || isPreparing,
    progressPct: asksProgress ? progressPct : null,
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
      setSavedEvidence(
        await dataSource.createEvidence({
          workItemId: workItem.id,
          result,
          criteriaMet,
          comment: comment.trim(),
          photos,
          progressPct: asksProgress ? parseProgressPct(progressPct) : null,
        }),
      );
    } catch (caughtError) {
      setSaveError(
        caughtError instanceof Error ? caughtError.message : "No se pudo guardar la evidencia.",
      );
    } finally {
      setIsSaving(false);
    }
  }

  const footer = savedEvidence
    ? (
        <div className="flex flex-col gap-3 sm:flex-row sm:justify-end">
          <Link
            href={`/plan?workItem=${workItem.id}`}
            className="inline-flex min-h-12 items-center justify-center rounded-xl border border-line/15 bg-surface px-5 text-base font-semibold text-content-strong shadow-button hover:bg-hover/[0.04] md:min-h-11 md:text-sm"
          >
            Ver en el plano
          </Link>
          <Button onClick={onClose}>Registrar otra</Button>
        </div>
      )
    : (
        <div className="flex flex-col gap-2">
          {saveError && (
            <p role="alert" className="text-base text-red-700 md:text-sm">
              {saveError}
            </p>
          )}
          <div className="flex items-center justify-end gap-3">
            <Button variant="secondary" onClick={onClose}>
              Cancelar
            </Button>
            <Button className="flex-1 sm:flex-none" disabled={!canSubmit} onClick={handleSubmit}>
              {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
              {isSaving ? "Guardando…" : "Guardar evidencia"}
            </Button>
          </div>
        </div>
      );

  return (
    <Modal
      isOpen={isOpen}
      title={workItem.name}
      description={`${workItem.id} · ${zone?.name ?? "Sin recinto"}`}
      headerExtra={<StatusChip status={status} notes={statusNotes} className="mt-1 w-fit" />}
      onClose={onClose}
      footer={footer}
    >
      {savedEvidence
        ? <AuditConfirmationBody evidence={savedEvidence} />
        : (
            <div className="flex flex-col gap-6">
              {status === "cumplida" && (
                <p className="flex items-start gap-2 rounded-xl bg-brand-50 p-3 text-base text-brand-700 md:text-sm">
                  <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
                  Esta partida ya está cumplida. Puedes registrar otra evidencia igualmente.
                </p>
              )}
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
              {asksProgress && (
                <ProgressField value={progressPct} isRequired={result === "cumple"} onChange={setProgressPct} />
              )}
              <CommentField value={comment} onChange={setComment} />
            </div>
          )}
    </Modal>
  );
}

export function AuditModal({ workItem, ...contentProps }: AuditModalProps) {
  const snapshotRef = useRef<Omit<AuditModalContentProps, "isOpen"> | null>(null);
  const openCountRef = useRef(0);
  const wasOpenRef = useRef(false);
  const isOpen = workItem !== null;

  if (workItem) {
    snapshotRef.current = { ...contentProps, workItem };

    if (!wasOpenRef.current)
      openCountRef.current += 1;
  }

  wasOpenRef.current = isOpen;

  if (!snapshotRef.current)
    return null;

  return (
    <AuditModalContent
      key={`${snapshotRef.current.workItem.id}-${openCountRef.current}`}
      {...snapshotRef.current}
      isOpen={isOpen}
      onClose={contentProps.onClose}
    />
  );
}
