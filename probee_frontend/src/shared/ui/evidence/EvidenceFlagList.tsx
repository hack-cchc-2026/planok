import { ShieldAlert } from "lucide-react";
import { FLAG_DESCRIPTIONS, FLAG_LABELS } from "@/shared/lib/constants";
import type { Flag } from "@/types";

interface EvidenceFlagListProps {
  flags: Flag[];
}

export function EvidenceFlagList({ flags }: EvidenceFlagListProps) {
  if (flags.length === 0)
    return null;

  return (
    <ul className="flex flex-col gap-2">
      {flags.map((flag) => (
        <li
          key={flag}
          className="flex items-start gap-2.5 rounded-xl bg-red-50 p-3 text-base md:text-sm ring-1 ring-inset ring-red-600/20"
        >
          <ShieldAlert className="mt-0.5 h-[18px] w-[18px] shrink-0 text-red-700" aria-hidden />
          <div className="flex flex-col">
            <p className="font-semibold text-red-900">{FLAG_LABELS[flag]}</p>
            <p className="text-red-800">{FLAG_DESCRIPTIONS[flag]}</p>
          </div>
        </li>
      ))}
    </ul>
  );
}
