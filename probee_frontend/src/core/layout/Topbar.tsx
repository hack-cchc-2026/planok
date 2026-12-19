import { CalendarClock, LogOut } from "lucide-react";

import { ROLE_LABELS } from "@/shared/lib/constants";
import { formatLongDate } from "@/shared/lib/format";
import { Avatar, Badge, BrandMark } from "@/shared/ui";
import type { Actor } from "@/types";

interface TopbarProps {
  title: string;
  actor: Actor;
  simulatedToday: string | null;
  onSignOut: () => void;
}

export function Topbar({ title, actor, simulatedToday, onSignOut }: TopbarProps) {
  return (
    <header className="sticky top-0 z-20 flex min-h-16 items-center justify-between gap-3 border-b border-line/[0.08] bg-surface/85 px-4 backdrop-blur-md md:px-8">
      <div className="flex min-w-0 items-center gap-3">
        <BrandMark showName={false} className="md:hidden" />

        <div className="flex min-w-0 items-center gap-2 text-sm">
          <span className="hidden text-content-muted md:inline">Auditorio</span>
          <span aria-hidden className="hidden text-content-faint md:inline">/</span>
          <h1 className="truncate text-base font-semibold text-content-strong md:text-sm">
            {title}
          </h1>
        </div>
      </div>

      <div className="flex items-center gap-2">
        {simulatedToday && (
          <Badge
            tone="brand"
            icon={<CalendarClock className="h-3.5 w-3.5" aria-hidden />}
            className="hidden sm:inline-flex"
          >
            {`Hoy simulado: ${formatLongDate(simulatedToday)}`}
          </Badge>
        )}

        <div className="flex items-center gap-2 md:hidden">
          <Avatar name={actor.name} className="h-8 w-8" />
          <button
            type="button"
            onClick={onSignOut}
            aria-label={`Cambiar rol. Rol actual: ${ROLE_LABELS[actor.role]}`}
            className="flex h-11 w-11 items-center justify-center rounded-xl text-content-muted hover:bg-hover/[0.06]"
          >
            <LogOut className="h-5 w-5" aria-hidden />
          </button>
        </div>
      </div>
    </header>
  );
}
