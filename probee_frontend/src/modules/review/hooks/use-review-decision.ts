"use client";

import { useState } from "react";
import { useDataSource } from "@/shared/lib/data-source";
import type { Evidence, Result } from "@/types";
import { isRejectionReasonValid, normalizeRejectionReason } from "../lib";

export type ReviewMode = "idle" | "confirming_flags" | "rejecting";

const REVIEW_FAILED_MESSAGE = "No se pudo guardar la decisión.";

const PROGRESS_INVALID_MESSAGE = "El avance de la partida debe ser un número de 0 a 100.";

/** `asksProgress`: el proyecto paga por avance parcial y quien revisa puede anotar el % de la partida. */
export function useReviewDecision(evidence: Evidence, asksProgress = false) {
  const dataSource = useDataSource();
  const [mode, setMode] = useState<ReviewMode>("idle");
  const [reason, setReason] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [savedEvidence, setSavedEvidence] = useState<Evidence | null>(null);
  const [progressPct, setProgressPct] = useState(
    evidence.progressPct == null ? "" : String(evidence.progressPct).replace(".", ","),
  );
  const [pendingResult, setPendingResult] = useState<Result | undefined>(undefined);
  const currentEvidence = savedEvidence ?? evidence;

  async function submit(status: Evidence["status"], rejectionReason?: string, result?: Result) {
    const progress = status === "verificada" && asksProgress ? readProgress(progressPct) : null;
    if (progress === undefined) {
      setError(PROGRESS_INVALID_MESSAGE);
      setMode("idle");
      return;
    }

    setIsSaving(true);
    setError(null);

    try {
      setSavedEvidence(
        await dataSource.reviewEvidence({ evidenceId: evidence.id, status, rejectionReason, progressPct: progress, result }),
      );
      setMode("idle");
      setReason("");
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : REVIEW_FAILED_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  /** Con `result`, la revisión deja ese resultado final (por ejemplo «cumple» sobre una observación). */
  function requestConfirm(result?: Result) {
    setError(null);
    setPendingResult(result);

    if (currentEvidence.flags.length > 0) {
      setMode("confirming_flags");

      return;
    }

    void submit("verificada", undefined, result);
  }

  function requestReject() {
    setError(null);
    setMode("rejecting");
  }

  function cancel() {
    setError(null);
    setMode("idle");
  }

  function confirmWithFlags() {
    void submit("verificada", undefined, pendingResult);
  }

  function submitRejection() {
    if (!isRejectionReasonValid(reason))
      return;

    void submit("rechazada", normalizeRejectionReason(reason));
  }

  function reopen() {
    setError(null);
    void submit("pendiente");
  }

  return {
    evidence: currentEvidence,
    mode,
    reason,
    isSaving,
    error,
    asksProgress,
    progressPct,
    setProgressPct,
    setReason,
    requestConfirm,
    requestReject,
    cancel,
    confirmWithFlags,
    submitRejection,
    reopen,
  };
}

/** El % escrito: null si está vacío (se mantiene el que trajo la evidencia), undefined si no es válido. */
function readProgress(value: string): number | null | undefined {
  const normalized = value.trim().replace(",", ".");
  if (normalized === "")
    return null;

  const parsed = Number(normalized);
  return Number.isFinite(parsed) && parsed >= 0 && parsed <= 100 ? parsed : undefined;
}

export type ReviewDecision = ReturnType<typeof useReviewDecision>;
