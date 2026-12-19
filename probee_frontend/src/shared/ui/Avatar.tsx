import { cn } from "../lib/utils";

interface AvatarProps {
  name: string;
  className?: string;
}

export function Avatar({ name, className }: AvatarProps) {
  const initial = name.trim().charAt(0).toUpperCase();

  return (
    <span
      aria-hidden
      className={cn(
        "flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand-400 to-brand-700 text-sm font-semibold text-white shadow-button",
        className,
      )}
    >
      {initial}
    </span>
  );
}
