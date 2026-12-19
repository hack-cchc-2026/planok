import { Mic, Video } from "lucide-react";
import { formatDateTime } from "@/shared/lib/format";
import type { EvidenceMedia } from "@/types";

const MEGABYTE = 1024 * 1024;

function formatSize(bytes: number): string {
  return bytes >= MEGABYTE ? `${(bytes / MEGABYTE).toFixed(1).replace(".", ",")} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export function EvidenceMediaList({ media }: { media: EvidenceMedia[] }) {
  return (
    <ul className="flex flex-col gap-4">
      {media.map((item) => {
        const Icon = item.mediaType === "video" ? Video : Mic;
        return (
          <li key={item.sha256} className="flex flex-col gap-2">
            <p className="flex items-center gap-2 text-base text-content-strong md:text-sm">
              <Icon className="h-4 w-4 shrink-0 text-content-muted" aria-hidden />
              <span className="min-w-0 break-words font-medium">{item.filename}</span>
              <span className="text-content-muted">{`· ${formatSize(item.sizeBytes)}`}</span>
            </p>
            {item.mediaType === "video"
              ? <video controls preload="metadata" src={item.url} className="max-h-80 w-full rounded-xl bg-black" aria-label={`Video ${item.filename}`} />
              : <audio controls preload="metadata" src={item.url} className="w-full" aria-label={`Audio ${item.filename}`} />}
            <p className="text-base text-content-muted md:text-sm">{`Agregado por ${item.addedBy} · ${formatDateTime(item.addedAt)}`}</p>
          </li>
        );
      })}
    </ul>
  );
}
