import { cn } from "../lib/utils";

interface ProgressBarProps {
  value: number;
  plannedValue?: number;
  label: string;
  tone?: "brand" | "success" | "danger";
  className?: string;
}

const FILL_CLASSES = {
  brand: "bg-brand-600",
  success: "bg-emerald-600",
  danger: "bg-red-600",
};

export function ProgressBar({
  value,
  plannedValue,
  label,
  tone = "brand",
  className,
}: ProgressBarProps) {
  const clampedValue = Math.min(Math.max(value, 0), 100);

  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={clampedValue}
      className={cn("relative h-2.5 w-full rounded-full bg-line/[0.08]", className)}
    >
      <div
        className={cn("h-full rounded-full transition-[width] duration-500", FILL_CLASSES[tone])}
        style={{ width: `${clampedValue}%` }}
      />

      {plannedValue !== undefined && (
        <span
          aria-hidden
          className="absolute -top-1 h-[18px] w-0.5 rounded-full bg-content-strong"
          style={{ left: `${Math.min(Math.max(plannedValue, 0), 100)}%` }}
        />
      )}
    </div>
  );
}
