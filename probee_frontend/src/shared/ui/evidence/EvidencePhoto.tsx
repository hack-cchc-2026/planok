"use client";

import Image from "next/image";
import { useState } from "react";

interface EvidencePhotoProps {
  url: string;
  alt: string;
}

export function EvidencePhoto({ url, alt }: EvidencePhotoProps) {
  const [failed, setFailed] = useState(false);

  if (failed) {
    return (
      <div
        role="img"
        aria-label={alt}
        className="flex aspect-[16/10] w-full items-center justify-center rounded-xl bg-hover/5 text-base md:text-sm text-content-muted ring-1 ring-line/10"
      >
        Foto no disponible
      </div>
    );
  }

  return (
    <Image
      src={url}
      alt={alt}
      width={320}
      height={200}
      unoptimized
      onError={() => setFailed(true)}
      className="aspect-[16/10] w-full rounded-xl object-cover ring-1 ring-line/10"
    />
  );
}
