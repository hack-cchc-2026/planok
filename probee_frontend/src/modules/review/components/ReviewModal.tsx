"use client";

import { useRef } from "react";
import type { Evidence, WorkItem } from "@/types";
import { ReviewModalContent, type ReviewModalContentProps } from "./ReviewModalContent";

type ReviewSnapshot = Omit<ReviewModalContentProps, "isOpen">;

interface ReviewModalProps extends Omit<ReviewSnapshot, "evidence" | "workItem"> {
  evidence: Evidence | null;
  workItem: WorkItem | undefined;
}

export function ReviewModal({ evidence, workItem, ...contentProps }: ReviewModalProps) {
  const snapshotRef = useRef<ReviewSnapshot | null>(null);
  const openCountRef = useRef(0);
  const wasOpenRef = useRef(false);
  const isOpen = evidence !== null && workItem !== undefined;

  if (evidence && workItem) {
    snapshotRef.current = { ...contentProps, evidence, workItem };

    if (!wasOpenRef.current)
      openCountRef.current += 1;
  }

  wasOpenRef.current = isOpen;

  if (!snapshotRef.current)
    return null;

  return (
    <ReviewModalContent
      key={`${snapshotRef.current.evidence.id}-${openCountRef.current}`}
      {...snapshotRef.current}
      isOpen={isOpen}
      onClose={contentProps.onClose}
    />
  );
}
