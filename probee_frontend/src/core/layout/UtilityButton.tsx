import type { LucideIcon } from "lucide-react";

import { cn } from "@/shared/lib/utils";

interface UtilityButtonProps {
  icon: LucideIcon;
  label: string;
  hint?: string;
  collapsed: boolean;
  onClick?: () => void;
}

export function UtilityButton({
  icon: Icon,
  label,
  hint,
  collapsed,
  onClick,
}: UtilityButtonProps) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      onClick={onClick}
      className={cn(
        "group relative flex min-h-[44px] items-center rounded-xl text-sm font-medium text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.05] hover:text-content focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
        collapsed ? "w-11 justify-center" : "gap-3 px-3",
      )}
    >
      <Icon className="h-5 w-5 shrink-0" aria-hidden />

      {collapsed
        ? <span className="sr-only">{label}</span>
        : (
            <>
              <span className="flex-1 truncate text-left">{label}</span>

              {hint && (
                <kbd className="rounded-md border border-line/10 bg-hover/[0.05] px-1.5 py-0.5 text-[0.625rem] font-medium text-content-faint">
                  {hint}
                </kbd>
              )}
            </>
          )}
    </button>
  );
}
