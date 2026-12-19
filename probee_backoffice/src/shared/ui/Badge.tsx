import type { ReactNode } from "react";
import { cn } from "../lib/utils";

const TONE_CLASSES = {
  success: "bg-emerald-50 text-emerald-800 ring-emerald-600/25",
  danger: "bg-red-50 text-red-800 ring-red-600/25",
  neutral: "bg-slate-100 text-slate-700 ring-slate-500/20",
  brand: "bg-brand-50 text-brand-800 ring-brand-600/25",
} as const;

interface BadgeProps {
  tone?: keyof typeof TONE_CLASSES;
  children: ReactNode;
  className?: string;
}

export function Badge({ tone = "neutral", children, className }: BadgeProps) {
  return (
    <span className={cn("inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset", TONE_CLASSES[tone], className)}>
      {children}
    </span>
  );
}
