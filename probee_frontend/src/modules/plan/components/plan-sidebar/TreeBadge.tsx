import { cn } from "@/shared/lib/utils";

interface TreeBadgeProps {
  label: string;
  color: string;
  className?: string;
}

export function TreeBadge({ label, color, className }: TreeBadgeProps) {
  return (
    <span
      aria-hidden
      className={cn(
        "flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-[0.6875rem] font-bold text-white",
        className,
      )}
      style={{ backgroundColor: color }}
    >
      {label}
    </span>
  );
}
