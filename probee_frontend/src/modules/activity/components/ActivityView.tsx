"use client";

import { History } from "lucide-react";
import { useCallback, useState } from "react";
import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { formatDateTime } from "@/shared/lib/format";
import { useAsyncData } from "@/shared/lib/hooks";
import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { Badge, Button, Card, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";
import type { ActivityEntry, TenantUserSummary } from "@/types";
import { CHANNEL_LABELS, STATUS_LABELS, STATUS_TONES } from "../lib/activity-labels";
import { getUsage, sumUsage } from "../lib/activity-usage";
import { UsageDetail, UsageSummary } from "./ActivityUsage";

const PAGE_SIZE = 50;

export function ActivityView() {
  const api = useApi();
  const { user } = useSession();
  const canSeeEveryone = hasPermission(user?.permissions, "users", "read");
  const [userId, setUserId] = useState<string>("");
  const [channel, setChannel] = useState<string>("");
  const [extra, setExtra] = useState<ActivityEntry[]>([]);
  const [hasMore, setHasMore] = useState(true);
  const [moreError, setMoreError] = useState<string | null>(null);

  const buildPath = useCallback(
    (before?: number) => {
      const params = new URLSearchParams({ limit: String(PAGE_SIZE) });
      if (userId)
        params.set("userId", userId);
      if (channel)
        params.set("channel", channel);
      if (before)
        params.set("before", String(before));
      return `/activity?${params.toString()}`;
    },
    [userId, channel],
  );

  const load = useCallback(async () => {
    const [entries, users] = await Promise.all([
      api<ActivityEntry[]>(buildPath()),
      canSeeEveryone ? api<TenantUserSummary[]>("/users") : Promise.resolve([]),
    ]);
    setExtra([]);
    setHasMore(entries.length === PAGE_SIZE);
    return { entries, users };
  }, [api, buildPath, canSeeEveryone]);
  const { data, error, isLoading, reload } = useAsyncData(load);

  async function loadMore() {
    const all = [...(data?.entries ?? []), ...extra];
    const last = all[all.length - 1];
    if (!last)
      return;
    setMoreError(null);
    try {
      const next = await api<ActivityEntry[]>(buildPath(last.id));
      setExtra((current) => [...current, ...next]);
      setHasMore(next.length === PAGE_SIZE);
    } catch (caughtError) {
      setMoreError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  if (isLoading && !data)
    return <PageSkeleton />;
  if (error)
    return <ErrorState message={error} onRetry={reload} />;
  if (!data)
    return null;

  const entries = [...data.entries, ...extra];
  const usageTotals = sumUsage(entries);
  const selectClasses = "min-h-11 rounded-xl border border-line/20 bg-surface px-3 text-base text-content-strong md:text-sm";

  return (
    <div className="flex flex-col gap-6 p-4 md:p-8">
      <PageHeader
        title="Actividad"
        description={canSeeEveryone
          ? "Todo lo que hace cada persona en la web, con el asistente o con agentes MCP."
          : "Todo lo que hiciste en la web, con el asistente o con agentes MCP."}
      />
      <div className="flex flex-wrap gap-3">
        {canSeeEveryone && (
          <label className="flex flex-col gap-1 text-sm font-medium text-content-strong">
            Persona
            <select value={userId} onChange={(event) => setUserId(event.target.value)} className={selectClasses}>
              <option value="">Todas</option>
              {data.users.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
          </label>
        )}
        <label className="flex flex-col gap-1 text-sm font-medium text-content-strong">
          Canal
          <select value={channel} onChange={(event) => setChannel(event.target.value)} className={selectClasses}>
            <option value="">Todos</option>
            {Object.entries(CHANNEL_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
      </div>
      {usageTotals && <UsageSummary totals={usageTotals} />}
      <Card>
        {entries.length === 0
          ? <EmptyState icon={History} title="Sin actividad" message="Cuando haya acciones registradas, aparecerán aquí." />
          : (
              <ul className="divide-y divide-line/[0.06]">
                {entries.map((entry) => {
                  const usage = getUsage(entry.details);
                  return (
                  <li key={entry.id} className="flex flex-wrap items-center gap-x-3 gap-y-1 px-5 py-3">
                    <div className="min-w-0 flex-1">
                      <p className="font-medium text-content-strong">{entry.summary}</p>
                      <p className="text-sm text-content-muted">{`${entry.userName} · ${formatDateTime(entry.createdAt)}`}</p>
                    </div>
                    <Badge tone="brand">{CHANNEL_LABELS[entry.channel]}</Badge>
                    <Badge tone={STATUS_TONES[entry.status]}>{STATUS_LABELS[entry.status]}</Badge>
                    {usage && <UsageDetail usage={usage} />}
                  </li>
                  );
                })}
              </ul>
            )}
      </Card>
      {moreError && <p role="alert" className="text-sm text-red-700">{moreError}</p>}
      {hasMore && entries.length > 0 && (
        <div><Button variant="secondary" onClick={() => void loadMore()}>Ver más</Button></div>
      )}
    </div>
  );
}
