"use client";

import { useState } from "react";
import { useDataSource } from "@/shared/lib/data-source";
import type { Evidence } from "@/types";
import { isRejectionReasonValid, normalizeRejectionReason } from "../lib";

export type ReviewMode = "idle" | "confirming_flags" | "rejecting";

const REVIEW_FAILED_MESSAGE = "No se pudo guardar la decisión.";

export function useReviewDecision(evidence: Evidence) {
  const dataSource = useDataSource();
  const [mode, setMode] = useState<ReviewMode>("idle");
  const [reason, setReason] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [savedEvidence, setSavedEvidence] = useState<Evidence | null>(null);
  const currentEvidence = savedEvidence ?? evidence;

  async function submit(status: Evidence["status"], rejectionReason?: string) {
    setIsSaving(true);
    setError(null);

    try {
      setSavedEvidence(
        await dataSource.reviewEvidence({ evidenceId: evidence.id, status, rejectionReason }),
      );
      setMode("idle");
      setReason("");
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : REVIEW_FAILED_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  function requestConfirm() {
    setError(null);

    if (currentEvidence.flags.length > 0) {
      setMode("confirming_flags");

      return;
    }

    void submit("verificada");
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
    void submit("verificada");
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
    setReason,
    requestConfirm,
    requestReject,
    cancel,
    confirmWithFlags,
    submitRejection,
    reopen,
  };
}

export type ReviewDecision = ReturnType<typeof useReviewDecision>;
