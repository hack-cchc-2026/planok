"use client";

import { MapPin } from "lucide-react";
import { useState } from "react";
import { formatDateTime } from "@/shared/lib/format";
import { calculateDistanceMeters, formatDistance } from "@/shared/lib/geo";
import type { Geofence, Photo } from "@/types";
import { EvidencePhoto } from "./EvidencePhoto";
import { EvidencePhotoViewer } from "./EvidencePhotoViewer";

interface EvidencePhotoListProps {
  photos: Photo[];
  geofence: Geofence;
  workItemName: string;
  isZoomable?: boolean;
}

export function EvidencePhotoList({
  photos,
  geofence,
  workItemName,
  isZoomable = false,
}: EvidencePhotoListProps) {
  const [viewedIndex, setViewedIndex] = useState<number | null>(null);
  const viewedPhoto = viewedIndex === null ? null : photos[viewedIndex] ?? null;

  function buildAlt(index: number) {
    return `Foto ${index + 1} de la evidencia de ${workItemName}`;
  }

  return (
    <>
      <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {photos.map((photo, index) => {
          const distance = photo.lat !== null && photo.lon !== null
            ? calculateDistanceMeters(geofence.lat, geofence.lon, photo.lat, photo.lon)
            : null;

          return (
            <li key={`${photo.hash}-${index}`} className="flex flex-col gap-2">
              {isZoomable
                ? (
                    <button
                      type="button"
                      aria-label={`Ampliar foto ${index + 1}`}
                      onClick={() => setViewedIndex(index)}
                      className="rounded-xl outline-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                    >
                      <EvidencePhoto url={photo.url} alt={buildAlt(index)} />
                    </button>
                  )
                : <EvidencePhoto url={photo.url} alt={buildAlt(index)} />}
              <div className="flex flex-col gap-0.5 text-base md:text-sm text-content-muted">
                <p>{`Tomada: ${formatDateTime(photo.capturedAt)}`}</p>
                <p className="flex items-center gap-1.5">
                  <MapPin className="h-4 w-4 shrink-0" aria-hidden />
                  {distance === null
                    ? "Sin ubicación"
                    : `A ${formatDistance(distance)} del centro de la obra`}
                </p>
              </div>
            </li>
          );
        })}
      </ul>
      <EvidencePhotoViewer
        photo={viewedPhoto}
        title={viewedIndex === null ? "Foto" : `Foto ${viewedIndex + 1} de ${photos.length}`}
        alt={viewedIndex === null ? "" : buildAlt(viewedIndex)}
        onClose={() => setViewedIndex(null)}
      />
    </>
  );
}
