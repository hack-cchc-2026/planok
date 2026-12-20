"use client";

import { useState } from "react";

import { Button, Modal } from "@/shared/ui";
import type { CriteriaProposal } from "@/types";

const MIN_LENGTH = 3;
const MAX_LENGTH = 300;

interface EditCriterionModalProps {
  proposal: CriteriaProposal | null;
  onClose: () => void;
  onSave: (proposal: CriteriaProposal, text: string) => Promise<void>;
}

export function EditCriterionModal({ proposal, onClose, onSave }: EditCriterionModalProps) {
  return (
    <Modal isOpen={proposal !== null} title="Editar criterio" onClose={onClose}>
      {proposal && <EditCriterionForm key={proposal.id} proposal={proposal} onClose={onClose} onSave={onSave} />}
    </Modal>
  );
}

function EditCriterionForm({ proposal, onClose, onSave }: { proposal: CriteriaProposal } & Omit<EditCriterionModalProps, "proposal">) {
  const [text, setText] = useState(proposal.text);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const trimmed = text.trim();
  const isValid = trimmed.length >= MIN_LENGTH && trimmed.length <= MAX_LENGTH;

  async function save() {
    setIsSaving(true);
    setError(null);

    try {
      await onSave(proposal, trimmed);
      onClose();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "No se pudo guardar el criterio.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="flex flex-col gap-3 text-sm">
      <p className="text-content-muted">{`${proposal.edtCode ?? proposal.workItemId} · ${proposal.workItemName}`}</p>
      <label htmlFor="criterion-text" className="font-semibold text-content-strong">Criterio</label>
      <textarea
        id="criterion-text"
        value={text}
        maxLength={MAX_LENGTH}
        rows={3}
        onChange={(event) => setText(event.target.value)}
        className="rounded-xl border border-line/20 bg-surface p-3 text-base text-content-strong md:text-sm"
      />
      <p className="text-sm text-content-muted">Una frase corta que se pueda verificar en terreno, con cantidades y códigos del plano.</p>
      {error && <p role="alert" className="font-semibold text-red-700">{error}</p>}
      <div className="flex items-center justify-end gap-3">
        <Button variant="secondary" disabled={isSaving} onClick={onClose}>Cancelar</Button>
        <Button disabled={isSaving || !isValid} onClick={save}>Guardar</Button>
      </div>
    </div>
  );
}
