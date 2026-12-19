import { cn } from "@/shared/lib/utils";

interface FullWidthDividerProps {
  collapsed: boolean;
}

export function FullWidthDivider({ collapsed }: FullWidthDividerProps) {
  return (
    <div
      aria-hidden
      className={cn("h-px bg-line/[0.08]", collapsed ? "-mx-2" : "-mx-3")}
    />
  );
}
