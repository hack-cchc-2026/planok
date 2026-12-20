"use client";

import { CheckCircle2, Loader2, MapPin, MapPinOff, Trash2, Video } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type ChangeEvent } from "react";
import { PhotoCapture } from "@/modules/audit/components/PhotoCapture";
import { useAuditPhotos } from "@/modules/audit/hooks";
import { readPosition, resolveCapturedAt } from "@/modules/audit/lib";
import { FLAG_LABELS, RESULT_LABELS } from "@/shared/lib/constants";
import { BrandMark, Button, Card } from "@/shared/ui";
import { CriteriaList } from "@/shared/ui/evidence";
import type { Flag } from "@/types";
import {
  CaptureError,
  type CaptureDetails,
  type CaptureSubmitResult,
  type CapturedMediaMeta,
  fetchCapture,
  readCaptureToken,
  submitCapture,
} from "../lib/capture-api";

const MAX_VIDEO_BYTES = 40 * 1024 * 1024;

interface CapturedVideo {
  id: string;
  file: File;
  meta: CapturedMediaMeta;
}

/** Los criterios de la partida; si el servidor no los manda, al menos los marcados como cumplidos. */
function captureCriteria(details: CaptureDetails): string[] {
  return details.workItem.criteria?.length ? details.workItem.criteria : details.criteriaMet;
}

type LocationState = "checking" | "ready" | "unavailable";

export function CaptureView() {
  const [token, setToken] = useState<string | null>(null);
  const [details, setDetails] = useState<CaptureDetails | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [location, setLocation] = useState<LocationState>("checking");
  const [videos, setVideos] = useState<CapturedVideo[]>([]);
  const [videoError, setVideoError] = useState<string | null>(null);
  const [isSending, setIsSending] = useState(false);
  const [sendError, setSendError] = useState<string | null>(null);
  const [done, setDone] = useState<CaptureSubmitResult | null>(null);
  const videoInputRef = useRef<HTMLInputElement>(null);
  const { photos, isPreparing, error: photoError, addFiles, removePhoto } = useAuditPhotos();

  const checkLocation = useCallback(async () => {
    setLocation("checking");
    setLocation((await readPosition()) ? "ready" : "unavailable");
  }, []);

  useEffect(() => {
    const current = readCaptureToken();
    setToken(current);
    if (!current) {
      setLoadError("Este enlace no es válido. Pide uno nuevo al asistente.");
      return;
    }
    fetchCapture(current)
      .then(setDetails)
      .catch((error: unknown) => setLoadError(error instanceof CaptureError ? error.message : "No se pudo abrir el enlace."));
    // Pedir la ubicación al abrir: el teléfono muestra el permiso una sola vez y queda lista para las fotos.
    void checkLocation();
  }, [checkLocation]);

  async function handleVideo(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file)
      return;
    setVideoError(null);
    if (file.size > MAX_VIDEO_BYTES) {
      setVideoError("El video supera 40 MB. Graba uno más corto.");
      return;
    }
    const position = await readPosition();
    setVideos((current) => [
      ...current,
      {
        id: crypto.randomUUID(),
        file,
        meta: { hash: "", lat: position?.lat ?? null, lon: position?.lon ?? null, capturedAt: resolveCapturedAt(file.lastModified, new Date()) },
      },
    ]);
  }

  async function send() {
    if (!token || photos.length === 0)
      return;
    setIsSending(true);
    setSendError(null);
    const formData = new FormData();
    formData.set("photosMeta", JSON.stringify(photos.map((photo) => ({ hash: photo.hash, lat: photo.lat, lon: photo.lon, capturedAt: photo.capturedAt }))));
    photos.forEach((photo, index) => formData.append("photos", photo.file, `foto-${index + 1}.jpg`));
    formData.set("videosMeta", JSON.stringify(videos.map((video) => video.meta)));
    videos.forEach((video) => formData.append("videos", video.file, video.file.name || "video.mp4"));
    try {
      setDone(await submitCapture(token, formData));
      window.sessionStorage.removeItem("probee.capture-token");
    } catch (error) {
      setSendError(error instanceof CaptureError ? error.message : "No se pudo enviar. Intenta de nuevo.");
    } finally {
      setIsSending(false);
    }
  }

  const shell = (content: React.ReactNode) => (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col gap-5 px-4 pb-10 pt-6">
      <BrandMark />
      {content}
    </main>
  );

  if (done) {
    return shell(
      <Card className="flex flex-col items-center gap-3 p-6 text-center">
        <CheckCircle2 className="h-12 w-12 text-emerald-600" aria-hidden />
        <h1 className="text-xl font-semibold text-content-strong">{`Evidencia ${done.evidenceId} registrada`}</h1>
        <p className="text-base text-content">
          {done.hasLocation ? "Quedó con la ubicación de tu teléfono." : "Quedó sin ubicación: quien revisa lo verá marcado."}
        </p>
        {done.flags.length > 0 && (
          <p className="text-base text-content-muted">{`Advertencias: ${done.flags.map((flag) => FLAG_LABELS[flag as Flag] ?? flag).join(", ")}`}</p>
        )}
        <p className="text-base font-medium text-content-strong">Vuelve al chat y escribe «listo».</p>
      </Card>,
    );
  }

  if (loadError)
    return shell(<Card className="p-6 text-base text-content" role="alert">{loadError}</Card>);

  if (!details) {
    return shell(
      <p role="status" className="flex items-center gap-2 text-base text-content-muted">
        <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
        Abriendo el enlace…
      </p>,
    );
  }

  if (details.status !== "pending") {
    return shell(
      <Card className="p-6 text-base text-content" role="alert">
        {details.status === "completed" ? `Este enlace ya se usó: la evidencia ${details.evidenceId} está registrada.` : "Este enlace ya venció. Pide uno nuevo al asistente."}
      </Card>,
    );
  }

  return shell(
    <>
      <header className="flex flex-col gap-1">
        <p className="text-sm text-content-muted">{`${details.organization} · ${details.project.name} · ${details.userName}`}</p>
        <h1 className="text-xl font-semibold text-content-strong">{`${details.workItem.id} · ${details.workItem.name}`}</h1>
        <p className="text-base text-content">{`Resultado: ${RESULT_LABELS[details.result]}`}</p>
        {details.comment && <p className="text-base text-content-muted">{details.comment}</p>}
      </header>

      {captureCriteria(details).length > 0 && (
        <section aria-label="Criterios de calidad" className="flex flex-col gap-2">
          <h2 className="text-sm font-semibold text-content-strong">Criterios de calidad</h2>
          <CriteriaList criteria={captureCriteria(details)} criteriaMet={details.criteriaMet} sources={details.workItem.criteriaSources} />
        </section>
      )}

      <Card className="flex items-start gap-3 p-4">
        {location === "ready"
          ? <MapPin className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" aria-hidden />
          : location === "checking"
            ? <Loader2 className="mt-0.5 h-5 w-5 shrink-0 animate-spin text-content-muted" aria-hidden />
            : <MapPinOff className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" aria-hidden />}
        <div className="flex flex-1 flex-col gap-2 text-base">
          <p className="text-content-strong">
            {location === "ready" ? "Ubicación del teléfono lista" : location === "checking" ? "Buscando la ubicación del teléfono…" : "Sin ubicación del teléfono"}
          </p>
          {location === "unavailable" && (
            <>
              <p className="text-content-muted">Permite la ubicación para este sitio en tu navegador. Sin ella, la evidencia quedará marcada sin ubicación.</p>
              <Button variant="secondary" size="sm" onClick={() => void checkLocation()}>Reintentar ubicación</Button>
            </>
          )}
        </div>
      </Card>

      <PhotoCapture photos={photos} isPreparing={isPreparing} error={photoError} onAddFiles={(files) => void addFiles(files)} onRemove={removePhoto} allowGallery={false} />

      <section aria-labelledby="videos-title" className="flex flex-col gap-3">
        <h2 id="videos-title" className="text-base font-semibold text-content-strong">Video (opcional)</h2>
        {details.preloadedMedia > 0 && (
          <p className="text-base text-content-muted">
            {details.preloadedMedia === 1 ? "Ya incluye 1 video que enviaste por el chat." : `Ya incluye ${details.preloadedMedia} videos que enviaste por el chat.`}
          </p>
        )}
        <input ref={videoInputRef} type="file" accept="video/*" capture="environment" className="hidden" onChange={(event) => void handleVideo(event)} />
        <Button variant="secondary" disabled={videos.length >= details.maxVideos} onClick={() => videoInputRef.current?.click()}>
          <Video className="h-5 w-5" aria-hidden />
          Grabar video
        </Button>
        {videoError && <p role="alert" className="text-base text-red-700">{videoError}</p>}
        {videos.length > 0 && (
          <ul className="flex flex-col gap-2">
            {videos.map((video, index) => (
              <li key={video.id} className="flex items-center gap-2 rounded-xl bg-canvas px-3 py-2 text-base">
                <Video className="h-4 w-4 shrink-0 text-content-muted" aria-hidden />
                <span className="min-w-0 flex-1 truncate">{`Video ${index + 1} · ${(video.file.size / 1024 / 1024).toFixed(1).replace(".", ",")} MB`}</span>
                <button
                  type="button"
                  aria-label={`Quitar video ${index + 1}`}
                  onClick={() => setVideos((current) => current.filter((item) => item.id !== video.id))}
                  className="flex h-11 w-11 items-center justify-center rounded-full text-content-muted hover:bg-hover/[0.06]"
                >
                  <Trash2 className="h-5 w-5" aria-hidden />
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      {sendError && <p role="alert" className="text-base text-red-700">{sendError}</p>}
      <Button disabled={photos.length === 0 || isPreparing || isSending} onClick={() => void send()}>
        {isSending ? <><Loader2 className="h-5 w-5 animate-spin" aria-hidden />Enviando…</> : "Registrar evidencia"}
      </Button>
      {photos.length === 0 && <p className="text-center text-sm text-content-muted">Toma al menos una foto para registrar.</p>}
    </>,
  );
}
