import type { InputHTMLAttributes } from "react";

interface FieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string;
  label: string;
  hint?: string;
  error?: string | null;
}

export function Field({ id, label, hint, error, ...inputProps }: FieldProps) {
  const describedBy = [hint && !error && `${id}-hint`, error && `${id}-error`].filter(Boolean).join(" ");

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium text-content-strong">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy || undefined}
        className="min-h-11 rounded-xl border border-line/20 bg-surface px-3.5 text-base text-content-strong shadow-button placeholder:text-content-faint hover:border-line/30 disabled:bg-canvas disabled:text-content-muted aria-[invalid=true]:border-red-500 md:text-sm"
        {...inputProps}
      />
      {hint && !error && <p id={`${id}-hint`} className="text-sm text-content-muted">{hint}</p>}
      {error && <p id={`${id}-error`} role="alert" className="text-sm text-red-700">{error}</p>}
    </div>
  );
}
