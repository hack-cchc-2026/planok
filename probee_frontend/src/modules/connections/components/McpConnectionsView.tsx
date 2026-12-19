"use client";

import { PlugZap, ShieldCheck } from "lucide-react";
import { useCallback, useState } from "react";
import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { formatDateTime } from "@/shared/lib/format";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Button, Card, CopyButton, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";
import type { McpInfo } from "@/types";
import { buildClientConfigs } from "../lib/build-client-configs";

export function McpConnectionsView() {
  const api = useApi();
  const load = useCallback(() => api<McpInfo>("/mcp/connections"), [api]);
  const { data, error, isLoading, reload } = useAsyncData(load);
  const [actionError, setActionError] = useState<string | null>(null);

  async function revoke(clientId: string) {
    if (!window.confirm("El agente perderá el acceso y tendrá que volver a conectarse. ¿Continuar?"))
      return;
    setActionError(null);
    try {
      await api(`/mcp/connections/${encodeURIComponent(clientId)}`, { method: "DELETE" });
      reload();
    } catch (caughtError) {
      setActionError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  if (isLoading && !data)
    return <PageSkeleton />;
  if (error)
    return <ErrorState message={error} onRetry={reload} />;
  if (!data)
    return null;

  return (
    <div className="flex flex-col gap-6 p-4 md:p-8">
      <PageHeader
        title="Agentes MCP"
        description="Conecta tu agente (Claude, VS Code, Cursor) a Probee. Inicias sesión con tu cuenta; no copias claves ni tokens."
      />
      <Card className="flex flex-col gap-3 p-5">
        <h2 className="text-base font-semibold text-content-strong">URL del servidor MCP</h2>
        <div className="flex flex-wrap items-center gap-2">
          <code className="min-w-0 flex-1 break-all rounded-xl bg-canvas px-3 py-2.5 font-mono text-sm text-content-strong">{data.mcpUrl}</code>
          <CopyButton value={data.mcpUrl} />
        </div>
        <p className="flex items-start gap-2 text-sm text-content-muted">
          <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" aria-hidden />
          {data.canWrite
            ? "Al conectar, el agente podrá consultar y, si lo autorizas, registrar datos con tus mismos permisos. Todo queda en tu actividad."
            : "Con tus permisos, el agente solo podrá consultar. Todo queda en tu actividad."}
        </p>
      </Card>
      <div className="grid gap-4 lg:grid-cols-2">
        {buildClientConfigs(data.mcpUrl).map((config) => (
          <Card key={config.id} className="flex flex-col gap-3 p-5">
            <h3 className="text-base font-semibold text-content-strong">{config.name}</h3>
            <ol className="flex list-decimal flex-col gap-1 pl-5 text-sm text-content">
              {config.steps.map((step) => <li key={step}>{step}</li>)}
              <li>Se abrirá Probee en el navegador: ingresa tu organización, correo y contraseña, y presiona Permitir.</li>
            </ol>
            {config.snippet && (
              <div className="flex flex-col gap-2">
                <pre className="overflow-x-auto rounded-xl bg-space-900 p-3 font-mono text-xs text-frost-100">{config.snippet}</pre>
                <div><CopyButton value={config.snippet} label="Copiar configuración" /></div>
              </div>
            )}
          </Card>
        ))}
      </div>
      <Card className="flex flex-col gap-3 p-5">
        <h2 className="text-base font-semibold text-content-strong">Agentes conectados</h2>
        {actionError && <p role="alert" className="text-sm text-red-700">{actionError}</p>}
        {data.connections.length === 0
          ? <EmptyState icon={PlugZap} title="Sin agentes conectados" message="Cuando conectes un agente, aparecerá aquí y podrás desconectarlo." />
          : (
              <ul className="divide-y divide-line/[0.06]">
                {data.connections.map((connection) => (
                  <li key={connection.clientId} className="flex flex-wrap items-center gap-3 py-3">
                    <div className="min-w-0 flex-1">
                      <p className="font-medium text-content-strong">{connection.clientName}</p>
                      <p className="text-sm text-content-muted">{`Conectado el ${formatDateTime(connection.connectedAt)}`}</p>
                    </div>
                    <Badge tone={connection.scope.includes("write") ? "warning" : "neutral"}>
                      {connection.scope.includes("write") ? "Consulta y registra" : "Solo consulta"}
                    </Badge>
                    <Button size="sm" variant="secondary" onClick={() => void revoke(connection.clientId)}>Desconectar</Button>
                  </li>
                ))}
              </ul>
            )}
      </Card>
    </div>
  );
}
