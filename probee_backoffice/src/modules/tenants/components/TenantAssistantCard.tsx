"use client";

import { Bot } from "lucide-react";
import { useCallback, useState } from "react";
import { ApiError, type PlatformApi, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Button, Card, FormError } from "@/shared/ui";
import type { Tenant } from "@/types/platform";

const MAX_INSTRUCTIONS = 4000;

interface TenantAssistantCardProps {
  api: PlatformApi;
  tenant: Tenant;
  onTenantChange: (tenant: Tenant) => void;
}

export function TenantAssistantCard({ api, tenant, onTenantChange }: TenantAssistantCardProps) {
  const load = useCallback(() => api.getIntegrations(), [api]);
  const { data: integrations } = useAsyncData(load);
  const [instructions, setInstructions] = useState(tenant.assistantInstructions);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const isEnabled = tenant.enabledModules.includes("assistant");

  async function save() {
    setIsSaving(true);
    setError(null);
    setNotice(null);
    try {
      onTenantChange(await api.updateTenant(tenant.id, { assistantInstructions: instructions }));
      setNotice("Instrucciones guardadas.");
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <Card className="flex flex-col gap-4 p-5">
      <header className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="flex items-center gap-2 text-base font-semibold text-content-strong">
            <Bot className="h-[18px] w-[18px]" aria-hidden />
            Asistente
          </h2>
          <p className="text-sm text-content-muted">Opera el sistema con los permisos de cada usuario. Cada acción queda en su actividad.</p>
        </div>
        <Badge tone={isEnabled ? "success" : "neutral"}>{isEnabled ? "Módulo habilitado" : "Módulo deshabilitado"}</Badge>
      </header>
      {integrations && (
        <p className="text-sm text-content">
          {integrations.assistantProvider === "bedrock"
            ? <>Modelo: <code className="rounded bg-canvas px-1.5 py-0.5 font-mono text-xs">{integrations.assistantModel}</code> en Amazon Bedrock.</>
            : "El servidor no tiene un modelo configurado (ASSISTANT_PROVIDER=disabled)."}
        </p>
      )}
      <div className="flex flex-col gap-1.5">
        <label htmlFor="assistant-instructions" className="text-sm font-medium text-content-strong">Instrucciones para esta organización</label>
        <textarea
          id="assistant-instructions"
          rows={5}
          maxLength={MAX_INSTRUCTIONS}
          value={instructions}
          onChange={(event) => setInstructions(event.target.value)}
          placeholder="Por ejemplo: trata de usted, usa los nombres de recintos del contrato, resume en tres puntos."
          className="rounded-xl border border-line/20 bg-surface px-3.5 py-2.5 text-base text-content-strong placeholder:text-content-faint md:text-sm"
        />
        <p className="text-sm text-content-muted">Ajustan el tono y el contexto. No amplían los permisos de nadie.</p>
      </div>
      <FormError message={error} />
      {notice && <p role="status" className="text-sm text-emerald-700">{notice}</p>}
      <div className="flex justify-end">
        <Button onClick={() => void save()} disabled={isSaving}>{isSaving ? "Guardando…" : "Guardar instrucciones"}</Button>
      </div>
    </Card>
  );
}
