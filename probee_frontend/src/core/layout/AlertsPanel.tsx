import { Bell, ShieldAlert } from "lucide-react";

import type { Alert } from "./build-alerts";

interface AlertsPanelProps {
  alerts: Alert[];
}

export function AlertsPanel({ alerts }: AlertsPanelProps) {
  return (
    <div className="flex flex-col">
      <div className="px-2.5 pb-2 pt-1.5">
        <p className="text-sm font-semibold text-content-strong">Notificaciones</p>
      </div>

      <div className="-mx-1.5 h-px bg-line/[0.08]" />

      {alerts.length === 0
        ? (
            <div className="flex flex-col items-center gap-2 px-4 py-7 text-center">
              <span className="flex h-10 w-10 items-center justify-center rounded-full bg-hover/[0.06]">
                <Bell className="h-5 w-5 text-content-faint" aria-hidden />
              </span>
              <p className="text-sm font-medium text-content">No tienes notificaciones</p>
              <p className="text-xs leading-relaxed text-content-faint">
                Aquí verás las alertas de las evidencias que esperan revisión.
              </p>
            </div>
          )
        : (
            <ul className="flex max-h-80 flex-col overflow-y-auto py-1">
              {alerts.map((alert) => (
                <li key={alert.id} className="flex items-start gap-3 rounded-xl px-2.5 py-2.5">
                  <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-red-50 text-red-700 ring-1 ring-inset ring-red-600/20">
                    <ShieldAlert className="h-4 w-4" aria-hidden />
                  </span>

                  <div className="flex min-w-0 flex-col gap-0.5">
                    <p className="text-sm font-medium text-content-strong">{alert.title}</p>
                    <p className="text-xs text-content-muted">{alert.detail}</p>
                  </div>
                </li>
              ))}
            </ul>
          )}
    </div>
  );
}
