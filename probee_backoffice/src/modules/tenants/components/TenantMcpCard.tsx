"use client";

import { PlugZap } from "lucide-react";
import { useCallback } from "react";
import type { PlatformApi } from "@/shared/lib/api";
import { formatDate } from "@/shared/lib/format/format-date";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Card } from "@/shared/ui";
import type { Tenant, TenantUser } from "@/types/platform";

interface TenantMcpCardProps {
  api: PlatformApi;
  tenant: Tenant;
  users: TenantUser[];
}

export function TenantMcpCard({ api, tenant, users }: TenantMcpCardProps) {
  const load = useCallback(() => api.getTenantMcp(tenant.id), [api, tenant.id]);
  const { data } = useAsyncData(load);
  const names = new Map(users.map((user) => [user.id, user.name]));
  const isEnabled = tenant.enabledModules.includes("mcp");
  const snippet = JSON.stringify({ mcpServers: { probee: { url: tenant.mcpUrl } } }, null, 2);

  return (
    <Card className="flex flex-col gap-4 p-5">
      <header className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="flex items-center gap-2 text-base font-semibold text-content-strong">
            <PlugZap className="h-[18px] w-[18px]" aria-hidden />
            Conexión de agentes (MCP)
          </h2>
          <p className="text-sm text-content-muted">Cada persona conecta su agente con OAuth y su propia cuenta. No hay claves ni tokens compartidos.</p>
        </div>
        <Badge tone={isEnabled ? "success" : "neutral"}>{isEnabled ? "Módulo habilitado" : "Módulo deshabilitado"}</Badge>
      </header>
      <div className="flex flex-col gap-1.5">
        <p className="text-sm font-medium text-content-strong">URL del servidor MCP</p>
        <code className="break-all rounded-xl bg-canvas px-3 py-2 font-mono text-xs text-content-strong">{tenant.mcpUrl}</code>
      </div>
      <ol className="flex list-decimal flex-col gap-1 pl-5 text-sm text-content">
        <li>Da a la persona el permiso «Conexión de agentes (MCP)»: «Conectar» para consultar y «Registrar o cambiar» para escribir.</li>
        <li>La persona agrega la URL en su agente (Claude, VS Code, Cursor). En la app ve las instrucciones de cada uno, en «Agentes MCP».</li>
        <li>El agente abre Probee en el navegador; la persona ingresa con su organización, correo y contraseña y presiona Permitir.</li>
      </ol>
      <pre className="overflow-x-auto rounded-xl bg-space-900 p-3 font-mono text-xs text-frost-100">{snippet}</pre>
      <div className="flex flex-col gap-2">
        <p className="text-sm font-medium text-content-strong">Agentes conectados</p>
        {!data && <p className="text-sm text-content-muted">Cargando…</p>}
        {data && data.connections.length === 0 && <p className="text-sm text-content-muted">Nadie ha conectado un agente todavía.</p>}
        {data && data.connections.length > 0 && (
          <ul className="divide-y divide-line/[0.06] text-sm">
            {data.connections.map((connection) => (
              <li key={`${connection.userId}-${connection.clientId}`} className="flex flex-wrap items-center gap-2 py-2">
                <span className="flex-1 text-content-strong">{`${names.get(connection.userId) ?? "Usuario"} · ${connection.clientName}`}</span>
                <span className="text-content-muted">{formatDate(connection.connectedAt)}</span>
                <Badge tone={connection.scope.includes("write") ? "brand" : "neutral"}>{connection.scope.includes("write") ? "Consulta y registra" : "Solo consulta"}</Badge>
              </li>
            ))}
          </ul>
        )}
      </div>
    </Card>
  );
}
