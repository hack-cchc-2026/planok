"use client";

import { useEffect, useState } from "react";

export function UpdatePrompt() {
  const [registration, setRegistration] = useState<ServiceWorkerRegistration | null>(null);

  useEffect(() => {
    if (!("serviceWorker" in navigator))
      return;

    let isCurrent = true;

    async function watchForUpdates() {
      const readyRegistration = await navigator.serviceWorker.ready;

      if (!isCurrent)
        return;

      readyRegistration.addEventListener("updatefound", () => {
        const installingWorker = readyRegistration.installing;

        if (!installingWorker)
          return;

        installingWorker.addEventListener("statechange", () => {
          if (installingWorker.state === "installed" && navigator.serviceWorker.controller)
            setRegistration(readyRegistration);
        });
      });
    }

    watchForUpdates();

    return () => {
      isCurrent = false;
    };
  }, []);

  function handleUpdate() {
    registration?.waiting?.postMessage({ type: "SKIP_WAITING" });
    setRegistration(null);
    window.location.reload();
  }

  if (!registration)
    return null;

  return (
    <div className="fixed inset-x-4 bottom-24 z-[100] sm:inset-x-auto sm:bottom-6 sm:right-6 sm:w-80">
      <div className="flex items-center gap-3 rounded-xl border border-line/10 bg-elevated p-4 shadow-menu">
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium text-content-strong">Nueva versión disponible</p>
          <p className="mt-0.5 text-sm text-content-muted">
            Actualiza para obtener las últimas mejoras.
          </p>
        </div>
        <button
          type="button"
          onClick={handleUpdate}
          className="min-h-11 shrink-0 rounded-lg bg-brand-600 px-4 text-sm font-semibold text-white outline-none transition-colors hover:bg-brand-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          Actualizar
        </button>
      </div>
    </div>
  );
}
