import { Server, ShieldCheck } from "lucide-react";

import { Card, CopyButton } from "@/shared/ui";

interface McpServerCardProps {
  mcpUrl: string;
  canWrite: boolean;
}

export function McpServerCard({ mcpUrl, canWrite }: McpServerCardProps) {
  return (
    <Card className="flex h-full flex-col gap-4 p-5">
      <div className="flex items-center gap-3">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-50 text-brand-700 ring-1 ring-inset ring-brand-600/15">
          <Server className="h-5 w-5" aria-hidden />
        </span>
        <div className="flex min-w-0 flex-col">
          <h2 className="text-base font-semibold text-content-strong">Servidor MCP</h2>
          <p className="text-sm text-content-muted">Conecta Claude, VS Code o Cursor con tu cuenta.</p>
        </div>
      </div>
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
        <code className="min-w-0 flex-1 break-all rounded-xl bg-canvas px-3.5 py-3 font-mono text-sm text-content-strong">
          {mcpUrl}
        </code>
        <CopyButton value={mcpUrl} label="Copiar URL" />
      </div>
      <p className="flex items-start gap-2 text-base text-content-muted md:text-sm">
        <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" aria-hidden />
        {canWrite
          ? "El agente podrá consultar y, si lo autorizas, registrar datos con tus mismos permisos. No copias claves ni tokens y todo queda en tu actividad."
          : "Con tus permisos, el agente solo podrá consultar. No copias claves ni tokens y todo queda en tu actividad."}
      </p>
    </Card>
  );
}
