"use client";

import { History, SearchX } from "lucide-react";
import { useCallback, useMemo, useState } from "react";

import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { Button, EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";
import type { ActivityEntry, TenantUserSummary } from "@/types";

import { filterActivity, type ActivityStatusFilter } from "../lib/filter-activity";
import { sumUsage } from "../lib/activity-usage";
import { groupActivityByDay } from "../lib/group-activity-by-day";
import { summarizeActivity } from "../lib/summarize-activity";
import { ActivityEntryRow } from "./ActivityEntryRow";
import { ActivitySummaryCards } from "./ActivitySummaryCards";
import { ActivityToolbar } from "./ActivityToolbar";
import { UsageSummary } from "./ActivityUsage";

const PAGE_SIZE = 50;

export function ActivityView() {
  const api = useApi();
  const { user } = useSession();
  const canSeeEveryone = hasPermission(user?.permissions, "users", "read");
  const [userId, setUserId] = useState("");
  const [channel, setChannel] = useState("");
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<ActivityStatusFilter>("");
  const [extra, setExtra] = useState<ActivityEntry[]>([]);
  const [hasMore, setHasMore] = useState(true);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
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
  const entries = useMemo(() => [...(data?.entries ?? []), ...extra], [data, extra]);
  const visibleEntries = useMemo(() => filterActivity(entries, query, status), [entries, query, status]);
  const groups = useMemo(() => groupActivityByDay(visibleEntries, new Date()), [visibleEntries]);
  const summary = useMemo(() => summarizeActivity(entries), [entries]);
  const usageTotals = useMemo(() => sumUsage(entries), [entries]);

  async function loadMore() {
    const lastEntry = entries[entries.length - 1];

    if (!lastEntry)
      return;

    setIsLoadingMore(true);
    setMoreError(null);

    try {
      const next = await api<ActivityEntry[]>(buildPath(lastEntry.id));

      setExtra((current) => [...current, ...next]);
      setHasMore(next.length === PAGE_SIZE);
    } catch (caughtError) {
      setMoreError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsLoadingMore(false);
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
      <ActivityToolbar
        query={query}
        userId={userId}
        channel={channel}
        status={status}
        users={data.users}
        canSeeEveryone={canSeeEveryone}
        onQueryChange={setQuery}
        onUserChange={setUserId}
        onChannelChange={setChannel}
        onStatusChange={setStatus}
      />
      <ActivitySummaryCards summary={summary} canSeeEveryone={canSeeEveryone} />
      {usageTotals && <UsageSummary totals={usageTotals} />}
      {entries.length === 0 && (
        <EmptyState icon={History} title="Sin actividad" message="Cuando haya acciones registradas, aparecerán aquí." />
      )}
      {entries.length > 0 && groups.length === 0 && (
        <EmptyState icon={SearchX} title="Sin resultados" message="Ninguna acción coincide con la búsqueda o los filtros." />
      )}
      {groups.map((group) => (
        <section key={group.dayKey} aria-labelledby={`day-${group.dayKey}`} className="flex flex-col gap-3">
          <h2 id={`day-${group.dayKey}`} className="flex items-center gap-3 text-sm font-semibold uppercase tracking-[0.08em] text-content-faint">
            {group.label}
            <span className="tabular rounded-full bg-hover/[0.07] px-2 py-0.5 text-sm font-semibold normal-case tracking-normal text-content-muted">
              {group.entries.length}
            </span>
          </h2>
          <ol className="flex flex-col">
            {group.entries.map((entry) => (
              <ActivityEntryRow key={entry.id} entry={entry} showPerson={canSeeEveryone} />
            ))}
          </ol>
        </section>
      ))}
      {moreError && (
        <p role="alert" className="text-base text-red-700 md:text-sm">
          {moreError}
        </p>
      )}
      {hasMore && entries.length > 0 && (
        <div className="flex justify-center">
          <Button variant="secondary" disabled={isLoadingMore} onClick={() => void loadMore()}>
            {isLoadingMore ? "Cargando…" : "Ver actividad anterior"}
          </Button>
        </div>
      )}
    </div>
  );
}
