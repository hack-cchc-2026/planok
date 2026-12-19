import type { InputHTMLAttributes } from "react";
import { cn } from "../lib/utils";

interface CheckboxProps extends Omit<InputHTMLAttributes<HTMLInputElement>, "type"> {
  label: string;
  description?: string;
}

export function Checkbox({ label, description, className, ...inputProps }: CheckboxProps) {
  return (
    <label className={cn("flex min-h-11 cursor-pointer items-start gap-3 rounded-xl px-1 py-2", inputProps.disabled && "cursor-not-allowed opacity-60", className)}>
      <input
        type="checkbox"
        className="mt-0.5 h-5 w-5 shrink-0 cursor-pointer rounded border-line/30 accent-brand-600 disabled:cursor-not-allowed"
        {...inputProps}
      />
      <span className="flex flex-col gap-0.5">
        <span className="text-sm font-medium text-content-strong">{label}</span>
        {description && <span className="text-sm text-content-muted">{description}</span>}
      </span>
    </label>
  );
}
