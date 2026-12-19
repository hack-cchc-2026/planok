import type { LucideIcon } from "lucide-react";

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  message: string;
}

export function EmptyState({ icon: Icon, title, message }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center gap-3 px-6 py-10 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-50 text-brand-700 ring-1 ring-inset ring-brand-600/15">
        <Icon className="h-6 w-6" aria-hidden />
      </span>

      <div className="flex flex-col gap-1">
        <p className="text-base font-semibold text-content-strong">{title}</p>
        <p className="max-w-xs text-sm text-content-muted">{message}</p>
      </div>
    </div>
  );
}
