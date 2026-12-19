"use client";

import { Camera, Images, Loader2, X } from "lucide-react";
import { useRef, type ChangeEvent } from "react";

import { Button } from "@/shared/ui";
import type { PreparedPhoto } from "@/types";

import { MAX_PHOTOS } from "../lib";

interface PhotoCaptureProps {
  photos: PreparedPhoto[];
  isPreparing: boolean;
  error: string | null;
  onAddFiles: (files: File[]) => void;
  onRemove: (photoId: string) => void;
  /** Sin galería solo se puede usar la cámara: así la ubicación corresponde al momento de la foto. */
  allowGallery?: boolean;
}

export function PhotoCapture({
  photos,
  isPreparing,
  error,
  onAddFiles,
  onRemove,
  allowGallery = true,
}: PhotoCaptureProps) {
  const cameraInputRef = useRef<HTMLInputElement>(null);
  const galleryInputRef = useRef<HTMLInputElement>(null);
  const isFull = photos.length >= MAX_PHOTOS;

  function handleChange(event: ChangeEvent<HTMLInputElement>) {
    const files = Array.from(event.target.files ?? []);

    event.target.value = "";
    onAddFiles(files);
  }

  return (
    <section aria-labelledby="photos-title" className="flex flex-col gap-3">
      <div className="flex items-baseline justify-between gap-2">
        <h2 id="photos-title" className="text-base font-semibold text-content-strong">
          Fotos
        </h2>
        <span className="tabular text-sm text-content-muted">
          {`${photos.length} de ${MAX_PHOTOS}`}
        </span>
      </div>
      <input
        ref={cameraInputRef}
        type="file"
        accept="image/*"
        capture="environment"
        className="hidden"
        data-testid="camera-input"
        onChange={handleChange}
      />
      <input
        ref={galleryInputRef}
        type="file"
        accept="image/*"
        multiple
        className="hidden"
        data-testid="gallery-input"
        onChange={handleChange}
      />
      <div className={allowGallery ? "grid grid-cols-1 gap-3 sm:grid-cols-2" : "grid grid-cols-1 gap-3"}>
        <Button
          variant="primary"
          disabled={isFull || isPreparing}
          onClick={() => cameraInputRef.current?.click()}
        >
          <Camera className="h-5 w-5" aria-hidden />
          Tomar foto
        </Button>
        {allowGallery && (
          <Button
            variant="secondary"
            disabled={isFull || isPreparing}
            onClick={() => galleryInputRef.current?.click()}
          >
            <Images className="h-5 w-5" aria-hidden />
            Elegir de la galería
          </Button>
        )}
      </div>
      {isPreparing && (
        <p role="status" className="flex items-center gap-2 text-base text-content-muted md:text-sm">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
          Preparando la foto…
        </p>
      )}
      {error && (
        <p role="alert" className="text-base text-red-700 md:text-sm">
          {error}
        </p>
      )}
      {photos.length > 0 && (
        <ul className="grid grid-cols-3 gap-3">
          {photos.map((photo, index) => (
            <li
              key={photo.id}
              className="relative aspect-square overflow-hidden rounded-xl bg-canvas ring-1 ring-line/10"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={photo.previewUrl}
                alt={`Foto ${index + 1}`}
                className="h-full w-full object-cover"
              />
              <button
                type="button"
                aria-label={`Quitar foto ${index + 1}`}
                onClick={() => onRemove(photo.id)}
                className="absolute right-1 top-1 flex h-11 w-11 items-center justify-center rounded-full bg-black/60 text-white focus-visible:outline-2 focus-visible:outline-accent"
              >
                <X className="h-5 w-5" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
