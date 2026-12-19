"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import type { PreparedPhoto } from "@/types";

import { MAX_PHOTOS, PHOTO_PREPARATION_ERROR, preparePhoto } from "../lib";

export function useAuditPhotos() {
  const [photos, setPhotos] = useState<PreparedPhoto[]>([]);
  const [isPreparing, setIsPreparing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const photosRef = useRef<PreparedPhoto[]>([]);

  photosRef.current = photos;

  const addFiles = useCallback(async (files: File[]) => {
    const availableSlots = MAX_PHOTOS - photosRef.current.length;
    const selectedFiles = files.slice(0, Math.max(availableSlots, 0));

    if (selectedFiles.length === 0)
      return;

    setIsPreparing(true);
    setError(null);

    try {
      const prepared: PreparedPhoto[] = [];

      for (const file of selectedFiles)
        prepared.push(await preparePhoto(file));

      setPhotos((current) => [...current, ...prepared]);
    } catch {
      setError(PHOTO_PREPARATION_ERROR);
    } finally {
      setIsPreparing(false);
    }
  }, []);

  const removePhoto = useCallback((photoId: string) => {
    setPhotos((current) => {
      const removed = current.find((photo) => photo.id === photoId);

      if (removed)
        URL.revokeObjectURL(removed.previewUrl);

      return current.filter((photo) => photo.id !== photoId);
    });
  }, []);

  const clearPhotos = useCallback(() => {
    photosRef.current.forEach((photo) => URL.revokeObjectURL(photo.previewUrl));
    setPhotos([]);
    setError(null);
  }, []);

  useEffect(
    () => () => photosRef.current.forEach((photo) => URL.revokeObjectURL(photo.previewUrl)),
    [],
  );

  return { photos, isPreparing, error, addFiles, removePhoto, clearPhotos };
}
