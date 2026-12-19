import type { LucideIcon } from "lucide-react";

import { cn } from "@/shared/lib/utils";
import type { Role } from "@/types";

interface RoleOptionCardProps {
  role: Role;
  label: string;
  description: string;
  icon: LucideIcon;
  isSelected: boolean;
  onSelect: (role: Role) => void;
}

export function RoleOptionCard({
  role,
  label,
  description,
  icon: Icon,
  isSelected,
  onSelect,
}: RoleOptionCardProps) {
  return (
    <label
      className={cn(
        "flex min-h-14 cursor-pointer items-start gap-3.5 rounded-xl border p-4 transition-[border-color,background-color,box-shadow] duration-150 has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-accent",
        isSelected
          ? "border-accent bg-brand-50/70 shadow-card"
          : "border-line/[0.12] bg-surface hover:border-line/25",
      )}
    >
      <input
        type="radio"
        name="role"
        value={role}
        checked={isSelected}
        onChange={() => onSelect(role)}
        className="sr-only"
      />

      <span
        className={cn(
          "flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ring-1 ring-inset",
          isSelected
            ? "bg-brand-600 text-white ring-brand-600"
            : "bg-canvas text-content ring-line/10",
        )}
      >
        <Icon className="h-5 w-5" aria-hidden />
      </span>

      <span className="flex flex-col gap-0.5">
        <span className="text-base font-semibold text-content-strong">{label}</span>
        <span className="text-sm text-content-muted">{description}</span>
      </span>
    </label>
  );
}
