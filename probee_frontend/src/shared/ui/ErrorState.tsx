import { RefreshCw, WifiOff } from "lucide-react";

import { Button } from "./Button";
import { Card } from "./Card";

interface ErrorStateProps {
  message: string;
  onRetry: () => void;
}

export function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <Card role="alert" className="mx-auto mt-10 flex max-w-md flex-col items-center gap-4 p-8 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-red-50 text-red-700 ring-1 ring-inset ring-red-600/20">
        <WifiOff className="h-6 w-6" aria-hidden />
      </span>

      <div className="flex flex-col gap-1">
        <p className="text-base font-semibold text-content-strong">
          No pudimos cargar la información
        </p>
        <p className="text-sm text-content-muted">{message}</p>
      </div>

      <Button variant="secondary" onClick={onRetry}>
        <RefreshCw className="h-4 w-4" aria-hidden />
        Reintentar
      </Button>
    </Card>
  );
}
