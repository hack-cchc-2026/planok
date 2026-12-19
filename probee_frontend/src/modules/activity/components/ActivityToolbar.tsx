import { cn } from "@/shared/lib/utils";
import { ChevronUpDownIcon, SearchIcon } from "@/shared/ui/icons";
import type { TenantUserSummary } from "@/types";

import { CHANNEL_LABELS, STATUS_LABELS } from "../lib/activity-labels";
import type { ActivityStatusFilter } from "../lib/filter-activity";

const SELECT_CLASSES
  = "h-11 w-full appearance-none rounded-full border border-line/15 bg-elevated pl-4 pr-10 text-base text-content-strong shadow-sm outline-none transition-colors duration-150 hover:border-line/25 focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm";

interface ToolbarSelectProps {
  className?: string;
  label: string;
  value: string;
  options: Array<[string, string]>;
  onChange: (value: string) => void;
}

function ToolbarSelect({ className, label, value, options, onChange }: ToolbarSelectProps) {
  return (
    <div className={cn("relative min-w-0 sm:w-52", className)}>
      <select aria-label={label} value={value} onChange={(event) => onChange(event.target.value)} className={SELECT_CLASSES}>
        {options.map(([optionValue, optionLabel]) => (
          <option key={optionValue} value={optionValue}>{optionLabel}</option>
        ))}
      </select>
      <ChevronUpDownIcon className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
    </div>
  );
}

interface ActivityToolbarProps {
  query: string;
  userId: string;
  channel: string;
  status: ActivityStatusFilter;
  users: TenantUserSummary[];
  canSeeEveryone: boolean;
  onQueryChange: (query: string) => void;
  onUserChange: (userId: string) => void;
  onChannelChange: (channel: string) => void;
  onStatusChange: (status: ActivityStatusFilter) => void;
}

export function ActivityToolbar({
  query,
  userId,
  channel,
  status,
  users,
  canSeeEveryone,
  onQueryChange,
  onUserChange,
  onChannelChange,
  onStatusChange,
}: ActivityToolbarProps) {
  const channelOptions: Array<[string, string]> = [["", "Todo canal"], ...Object.entries(CHANNEL_LABELS)];
  const statusOptions: Array<[string, string]> = [["", "Todo estado"], ...Object.entries(STATUS_LABELS)];
  const userOptions: Array<[string, string]> = [["", "Todas las personas"], ...users.map((user): [string, string] => [user.id, user.name])];

  return (
    <header className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
      <div className="relative min-w-0 flex-1 lg:max-w-sm">
        <SearchIcon className="pointer-events-none absolute left-3.5 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-content-faint" />
        <input
          type="search"
          value={query}
          onChange={(event) => onQueryChange(event.target.value)}
          placeholder="Buscar acción o persona…"
          aria-label="Buscar acción o persona"
          className="h-11 w-full rounded-full border border-line/15 bg-elevated pl-11 pr-4 text-base text-content-strong shadow-sm outline-none transition placeholder:text-content-faint focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm"
        />
      </div>
      <div className="grid grid-cols-2 gap-2 sm:flex sm:flex-wrap sm:items-center">
        {canSeeEveryone && (
          <ToolbarSelect className="col-span-2" label="Persona" value={userId} options={userOptions} onChange={onUserChange} />
        )}
        <ToolbarSelect label="Canal" value={channel} options={channelOptions} onChange={onChannelChange} />
        <ToolbarSelect
          label="Estado"
          value={status}
          options={statusOptions}
          onChange={(value) => onStatusChange(value as ActivityStatusFilter)}
        />
      </div>
    </header>
  );
}
