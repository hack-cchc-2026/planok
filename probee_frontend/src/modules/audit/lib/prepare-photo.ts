import type { PreparedPhoto } from "@/types";

import { computeSha256 } from "./compute-sha256";
import { readPosition } from "./read-position";
import { resizePhoto } from "./resize-photo";
import { resolveCapturedAt } from "./resolve-captured-at";

export async function preparePhoto(file: File): Promise<PreparedPhoto> {
  const capturedAt = resolveCapturedAt(file.lastModified, new Date());
  const positionPromise = readPosition();
  const resized = await resizePhoto(file);
  const hash = await computeSha256(resized);
  const position = await positionPromise;

  return {
    id: crypto.randomUUID(),
    file: resized,
    previewUrl: URL.createObjectURL(resized),
    hash,
    lat: position?.lat ?? null,
    lon: position?.lon ?? null,
    capturedAt,
  };
}
