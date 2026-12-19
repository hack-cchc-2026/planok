import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

import { cn } from "@/shared/lib/utils";
import { Card } from "@/shared/ui";

export type KpiTone = "danger" | "success" | "neutral";

const TONE_CLASSES: Record<KpiTone, string> = {
  danger: "bg-red-50 text-red-700 ring-red-600/20",
  success: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  neutral: "bg-slate-100 text-slate-700 ring-slate-500/20",
};

interface KpiCardProps {
  icon: LucideIcon;
  label: string;
  tone: KpiTone;
  children: ReactNode;
}

export function KpiCard({ icon: Icon, label, tone, children }: KpiCardProps) {
  return (
    <Card className="flex flex-col gap-4 p-5">
      <div className="flex items-center gap-3">
        <span className={cn("flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ring-1 ring-inset", TONE_CLASSES[tone])}>
          <Icon className="h-5 w-5" aria-hidden />
        </span>
        <h2 className="text-base font-semibold text-content-strong">{label}</h2>
      </div>
      {children}
    </Card>
  );
}
