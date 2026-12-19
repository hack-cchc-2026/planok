import { Card } from "./Card";
import { Skeleton } from "./Skeleton";

export function LoadingState() {
  return (
    <Card role="status" aria-label="Cargando" className="flex flex-col gap-3 p-5">
      <Skeleton className="h-6 w-48" />
      <Skeleton className="h-12 w-full" />
      <Skeleton className="h-12 w-full" />
      <Skeleton className="h-12 w-full" />
    </Card>
  );
}
