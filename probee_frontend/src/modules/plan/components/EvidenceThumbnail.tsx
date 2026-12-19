import Image from "next/image";

import type { Evidence } from "@/types";

interface EvidenceThumbnailProps {
  evidence: Evidence;
  workItemName: string;
}

export function EvidenceThumbnail({ evidence, workItemName }: EvidenceThumbnailProps) {
  const photo = evidence.photos[0];

  if (!photo)
    return null;

  return (
    <Image
      src={photo.url}
      alt={`Foto de evidencia de ${workItemName}`}
      width={56}
      height={56}
      unoptimized
      className="h-14 w-14 shrink-0 rounded-lg object-cover ring-1 ring-line/10"
    />
  );
}
