"use client";

import Image from "next/image";
import { useRef } from "react";
import { Button, Modal } from "@/shared/ui";
import type { Photo } from "@/types";

interface ViewerContentProps {
  photo: Photo;
  title: string;
  alt: string;
}

interface EvidencePhotoViewerProps {
  photo: Photo | null;
  title: string;
  alt: string;
  onClose: () => void;
}

export function EvidencePhotoViewer({ photo, title, alt, onClose }: EvidencePhotoViewerProps) {
  const snapshotRef = useRef<ViewerContentProps | null>(null);

  if (photo)
    snapshotRef.current = { photo, title, alt };

  if (!snapshotRef.current)
    return null;

  return (
    <Modal
      isOpen={photo !== null}
      title={snapshotRef.current.title}
      onClose={onClose}
      footer={<Button className="w-full" variant="secondary" onClick={onClose}>Cerrar</Button>}
    >
      <Image
        src={snapshotRef.current.photo.url}
        alt={snapshotRef.current.alt}
        width={1200}
        height={900}
        unoptimized
        className="h-auto w-full rounded-xl"
      />
    </Modal>
  );
}
