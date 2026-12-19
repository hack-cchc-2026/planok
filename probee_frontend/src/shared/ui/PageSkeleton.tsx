import { Card } from "./Card";
import { Skeleton } from "./Skeleton";

export function PageSkeleton() {
  return (
    <div role="status" aria-label="Cargando" className="flex flex-col gap-6 p-4 md:p-8">
      <div className="flex flex-col gap-2">
        <Skeleton className="h-8 w-56" />
        <Skeleton className="h-4 w-80 max-w-full" />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_380px]">
        <Card className="p-5">
          <Skeleton className="h-[420px] w-full" />
        </Card>

        <Card className="flex flex-col gap-3 p-5">
          <Skeleton className="h-6 w-40" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
        </Card>
      </div>
    </div>
  );
}
