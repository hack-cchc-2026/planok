import { ChevronRight } from "lucide-react";
import { Fragment } from "react";

import type { Crumb } from "./build-breadcrumb";

interface BreadcrumbProps {
  crumbs: readonly Crumb[];
}

export function Breadcrumb({ crumbs }: BreadcrumbProps) {
  if (crumbs.length === 0)
    return null;

  const current = crumbs[crumbs.length - 1];

  return (
    <nav aria-label="Ruta de navegación" className="min-w-0">
      <ol className="hidden min-w-0 items-center gap-1.5 md:flex">
        {crumbs.map((crumb, index) => {
          const isLast = index === crumbs.length - 1;

          return (
            <Fragment key={`${crumb.label}-${index}`}>
              <li className="flex min-w-0 items-center">
                <span
                  aria-current={crumb.current ? "page" : undefined}
                  className={
                    crumb.current
                      ? "truncate text-sm font-bold tracking-tight text-content-strong"
                      : "truncate text-sm font-medium text-content-muted"
                  }
                >
                  {crumb.label}
                </span>
              </li>

              {!isLast && (
                <li aria-hidden className="flex shrink-0 items-center">
                  <ChevronRight className="h-3.5 w-3.5 text-content-faint/70" />
                </li>
              )}
            </Fragment>
          );
        })}
      </ol>

      <span
        aria-current="page"
        className="truncate text-base font-bold tracking-tight text-content-strong md:hidden"
      >
        {current?.label}
      </span>
    </nav>
  );
}
