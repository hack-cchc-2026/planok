import type { ReactNode } from "react";

interface PageHeaderProps {
  title: string;
  description: string;
  action?: ReactNode;
}

export function PageHeader({ title, description, action }: PageHeaderProps) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="text-2xl font-semibold tracking-tight text-content-strong">
          {title}
        </h1>
        <p className="max-w-2xl text-base text-content-muted md:text-sm">
          {description}
        </p>
      </div>

      {action}
    </header>
  );
}
