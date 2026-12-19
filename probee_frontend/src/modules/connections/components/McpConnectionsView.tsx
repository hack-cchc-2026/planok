"use client";

import { useCallback, useState } from "react";

import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { ErrorState, PageSkeleton } from "@/shared/ui";
import type { McpInfo } from "@/types";

import { buildClientConfigs } from "../lib/build-client-configs";
import { ConnectedAgentsCard } from "./ConnectedAgentsCard";
import { McpClientCard } from "./McpClientCard";
import { McpServerCard } from "./McpServerCard";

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
    <div className="flex w-full flex-col gap-6 px-4 py-4 md:px-6 md:py-6">
      <div className="grid gap-6 xl:grid-cols-3">
        <div className="flex min-w-0 flex-col xl:col-span-2">
          <McpServerCard mcpUrl={data.mcpUrl} canWrite={data.canWrite} />
        </div>
        <ConnectedAgentsCard
          connections={data.connections}
          error={actionError}
          onRevoke={(clientId) => void revoke(clientId)}
        />
      </div>
      <section aria-labelledby="mcp-clients-title" className="flex flex-col gap-3">
        <h2 id="mcp-clients-title" className="text-sm font-semibold uppercase tracking-[0.08em] text-content-faint">
          Cómo conectar tu agente
        </h2>
        <div className="grid gap-6 md:grid-cols-2">
          {buildClientConfigs(data.mcpUrl).map((config) => (
            <McpClientCard key={config.id} config={config} mcpUrl={data.mcpUrl} />
          ))}
        </div>
      </section>
    </div>
  );
}
