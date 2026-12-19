import { cn } from "../lib/utils";

interface BrandMarkProps {
  showName?: boolean;
  className?: string;
}

export function BrandMark({ showName = true, className }: BrandMarkProps) {
  return (
    <span className={cn("inline-flex items-center gap-2.5", className)}>
      <svg viewBox="0 0 36 36" className="h-9 w-9 shrink-0" aria-hidden>
        <rect width="36" height="36" rx="9" fill="#F26B1D" />
        <path
          d="m9.5 18.8 5.6 5.6L26.8 11.6"
          fill="none"
          stroke="#fff"
          strokeWidth="4.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>

      {showName && (
        <span className="text-lg font-semibold tracking-tight text-content-strong">
          Probee
        </span>
      )}
    </span>
  );
}
