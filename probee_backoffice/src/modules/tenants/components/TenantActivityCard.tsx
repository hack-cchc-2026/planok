"use client";

import { History } from "lucide-react";
import { useCallback, useState } from "react";
import type { PlatformApi } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Button, Card, EmptyState, ErrorState } from "@/shared/ui";
import type { ActivityEntry, TenantUser } from "@/types/platform";
import { getUsage, sumUsage } from "../lib/activity-usage";
import { UsageDetail, UsageSummary } from "./ActivityUsage";

const CHANNELS = { web: "Web", assistant: "Asistente", mcp: "Agente MCP" } as const;
const STATUSES = {
  success: { label: "Hecho", tone: "success" },
  denied: { label: "Sin permiso", tone: "danger" },
  error: { label: "Error", tone: "danger" },
} as const;
const DATE_TIME = new Intl.DateTimeFormat("es-CL", { dateStyle: "short", timeStyle: "short" });

interface TenantActivityCardProps {
  api: PlatformApi;
  tenantId: string;
  users: TenantUser[];
}

export function TenantActivityCard({ api, tenantId, users }: TenantActivityCardProps) {
  const [userId, setUserId] = useState("");
  const [channel, setChannel] = useState("");
  const [extra, setExtra] = useState<ActivityEntry[]>([]);

  const load = useCallback(async () => {
    setExtra([]);
    return api.listTenantActivity(tenantId, { userId: userId || undefined, channel: channel || undefined });
  }, [api, tenantId, userId, channel]);
  const { data, error, reload } = useAsyncData(load);
  const entries = [...(data ?? []), ...extra];
  const usageTotals = sumUsage(entries);

  async function loadMore() {
    const last = entries[entries.length - 1];
    if (last)
      setExtra([...extra, ...(await api.listTenantActivity(tenantId, { userId: userId || undefined, channel: channel || undefined, before: last.id }))]);
  }

  const selectClasses = "min-h-10 rounded-xl border border-line/20 bg-surface px-3 text-sm text-content-strong";

  return (
    <Card className="flex flex-col gap-4 p-5">
      <header>
        <h2 className="flex items-center gap-2 text-base font-semibold text-content-strong">
          <History className="h-[18px] w-[18px]" aria-hidden />
          Actividad por usuario
        </h2>
        <p className="text-sm text-content-muted">Todo lo que hace cada persona en la web, con el asistente y con agentes MCP.</p>
      </header>
      <div className="flex flex-wrap gap-3">
        <label className="flex flex-col gap-1 text-sm font-medium text-content-strong">
          Persona
          <select value={userId} onChange={(event) => setUserId(event.target.value)} className={selectClasses}>
            <option value="">Todas</option>
            {users.map((user) => <option key={user.id} value={user.id}>{user.name}</option>)}
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm font-medium text-content-strong">
          Canal
          <select value={channel} onChange={(event) => setChannel(event.target.value)} className={selectClasses}>
            <option value="">Todos</option>
            {Object.entries(CHANNELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
      </div>
      {usageTotals && <UsageSummary totals={usageTotals} />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && entries.length === 0 && <EmptyState icon={History} title="Sin actividad" message="No hay acciones con estos filtros." />}
      {entries.length > 0 && (
        <ul className="divide-y divide-line/[0.06]">
          {entries.map((entry) => {
            const usage = getUsage(entry.details);
            return (
            <li key={entry.id} className="flex flex-wrap items-center gap-x-3 gap-y-1 py-2.5 text-sm">
              <div className="min-w-0 flex-1">
                <p className="font-medium text-content-strong">{entry.summary}</p>
                <p className="text-content-muted">{`${entry.userName} (${entry.userEmail}) · ${DATE_TIME.format(new Date(entry.createdAt))}`}</p>
              </div>
              <Badge tone="brand">{CHANNELS[entry.channel]}</Badge>
              <Badge tone={STATUSES[entry.status].tone}>{STATUSES[entry.status].label}</Badge>
              {usage && <UsageDetail usage={usage} />}
            </li>
            );
          })}
        </ul>
      )}
      {data && data.length === 50 && <div><Button variant="secondary" size="sm" onClick={() => void loadMore()}>Ver más</Button></div>}
    </Card>
  );
}
