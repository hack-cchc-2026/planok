import { cn } from "../lib/utils";

interface BrandMarkProps {
  showName?: boolean;
  className?: string;
}

export function BrandMark({ showName = true, className }: BrandMarkProps) {
  return (
    <span className={cn("inline-flex items-center gap-2.5", className)}>
      <svg viewBox="0 0 36 36" className="h-9 w-9 shrink-0" aria-hidden>
        <rect width="36" height="36" rx="10" fill="#1d4ed8" />
        <path d="M0 10a10 10 0 0 1 10-10h16a10 10 0 0 1 10 10v8H0Z" fill="#608efa" opacity="0.45" />
        <path
          d="M9 12.5V9h3.5M23.5 9H27v3.5M27 23.5V27h-3.5M12.5 27H9v-3.5"
          fill="none"
          stroke="#fff"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="m13.2 18.4 3.3 3.3 6.4-6.9"
          fill="none"
          stroke="#fff"
          strokeWidth="2.4"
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
