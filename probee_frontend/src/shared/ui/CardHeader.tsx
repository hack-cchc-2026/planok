import type { ReactNode } from "react";

interface CardHeaderProps {
  title: string;
  description?: string;
  action?: ReactNode;
  titleId?: string;
}

export function CardHeader({ title, description, action, titleId }: CardHeaderProps) {
  return (
    <div className="flex items-start justify-between gap-4 px-5 pb-1 pt-5">
      <div className="flex min-w-0 flex-col gap-0.5">
        <h2 id={titleId} className="text-base font-semibold text-content-strong">
          {title}
        </h2>

        {description && (
          <p className="text-sm text-content-muted">{description}</p>
        )}
      </div>

      {action}
    </div>
  );
}
