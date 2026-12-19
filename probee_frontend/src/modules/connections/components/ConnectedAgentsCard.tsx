import { PlugZap } from "lucide-react";

import { formatDateTime } from "@/shared/lib/format";
import { Badge, Button, Card, CardHeader } from "@/shared/ui";
import type { McpInfo } from "@/types";

interface ConnectedAgentsCardProps {
  connections: McpInfo["connections"];
  error: string | null;
  onRevoke: (clientId: string) => void;
}

export function ConnectedAgentsCard({ connections, error, onRevoke }: ConnectedAgentsCardProps) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader
        title="Agentes conectados"
        description={connections.length === 1 ? "1 agente con acceso." : `${connections.length} agentes con acceso.`}
      />
      <div className="flex flex-1 flex-col gap-3 px-5 pb-5 pt-3">
        {error && (
          <p role="alert" className="text-base text-red-700 md:text-sm">
            {error}
          </p>
        )}
        {connections.length === 0
          ? (
              <div className="flex flex-1 items-center gap-3 rounded-2xl border border-dashed border-line/20 p-4">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-50 text-brand-700 ring-1 ring-inset ring-brand-600/15">
                  <PlugZap className="h-5 w-5" aria-hidden />
                </span>
                <div className="flex min-w-0 flex-col gap-0.5">
                  <p className="text-base font-semibold text-content-strong md:text-sm">Sin agentes conectados</p>
                  <p className="text-base text-content-muted md:text-sm">
                    Cuando conectes un agente, aparecerá aquí y podrás desconectarlo.
                  </p>
                </div>
              </div>
            )
          : (
              <ul className="flex flex-col gap-2">
                {connections.map((connection) => {
                  const canWrite = connection.scope.includes("write");

                  return (
                    <li key={connection.clientId} className="flex flex-col gap-3 rounded-xl bg-canvas p-3.5">
                      <div className="flex items-start justify-between gap-3">
                        <div className="min-w-0">
                          <p className="truncate text-base font-medium text-content-strong md:text-sm">{connection.clientName}</p>
                          <p className="text-sm text-content-muted">{`Conectado el ${formatDateTime(connection.connectedAt)}`}</p>
                        </div>
                        <Badge tone={canWrite ? "warning" : "neutral"}>
                          {canWrite ? "Consulta y registra" : "Solo consulta"}
                        </Badge>
                      </div>
                      <Button size="sm" variant="secondary" className="w-full sm:w-fit" onClick={() => onRevoke(connection.clientId)}>
                        Desconectar
                      </Button>
                    </li>
                  );
                })}
              </ul>
            )}
      </div>
    </Card>
  );
}
