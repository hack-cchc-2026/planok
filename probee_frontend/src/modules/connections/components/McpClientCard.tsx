import { Bot } from "lucide-react";

import { Card, CopyButton } from "@/shared/ui";

import type { ClientConfig } from "../lib/build-client-configs";

const SIGN_IN_STEP
  = "Se abrirá Probee en el navegador: ingresa tu organización, correo y contraseña, y presiona Permitir.";

interface McpClientCardProps {
  config: ClientConfig;
  mcpUrl: string;
}

export function McpClientCard({ config, mcpUrl }: McpClientCardProps) {
  const steps = [...config.steps, SIGN_IN_STEP];

  return (
    <Card className="flex h-full min-w-0 flex-col gap-4 p-5">
      <div className="flex items-center gap-3">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-slate-100 text-slate-700 ring-1 ring-inset ring-slate-500/20">
          <Bot className="h-5 w-5" aria-hidden />
        </span>
        <h3 className="text-base font-semibold text-content-strong">{config.name}</h3>
      </div>
      <ol className="flex flex-col gap-2.5">
        {steps.map((step, index) => (
          <li key={step} className="flex gap-3 text-base text-content md:text-sm">
            <span className="tabular flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-canvas text-sm font-semibold text-content-strong">
              {index + 1}
            </span>
            <span className="min-w-0 pt-0.5">{step}</span>
          </li>
        ))}
      </ol>
      <div className="mt-auto flex min-w-0 flex-col gap-2">
        <pre
          tabIndex={0}
          aria-label={config.snippet ? `Configuración para ${config.name}` : "URL del servidor MCP"}
          className="overflow-x-auto rounded-xl bg-space-900 p-3.5 font-mono text-sm leading-relaxed text-frost-100 focus-visible:outline-2 focus-visible:outline-accent"
        >
          {config.snippet ?? mcpUrl}
        </pre>
        <div>
          <CopyButton
            value={config.snippet ?? mcpUrl}
            label={config.snippet ? "Copiar configuración" : "Copiar URL"}
          />
        </div>
      </div>
    </Card>
  );
}
