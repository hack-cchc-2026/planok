import { CheckCircle2, CircleAlert, FileText, Loader2, Wrench } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import type { AssistantMessage } from "@/types";

const IMAGE_KINDS = new Set(["jpeg", "png", "webp", "gif"]);

export function MessageBubble({ message }: { message: AssistantMessage }) {
  const isUser = message.role === "user";

  return (
    <li className={cn("flex flex-col gap-2", isUser ? "items-end" : "items-start")}>
      {message.toolCalls.length > 0 && (
        <ul className="flex flex-wrap gap-1.5" aria-label="Acciones del asistente">
          {message.toolCalls.map((call) => (
            <li
              key={call.toolUseId}
              className={cn(
                "inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset",
                call.status === "error" ? "bg-red-50 text-red-800 ring-red-600/20" : "bg-brand-50 text-brand-800 ring-brand-600/20",
              )}
            >
              {call.status === "success" && <CheckCircle2 className="h-3.5 w-3.5" aria-hidden />}
              {call.status === "error" && <CircleAlert className="h-3.5 w-3.5" aria-hidden />}
              {call.status === "pending" && <Wrench className="h-3.5 w-3.5" aria-hidden />}
              {call.title}
            </li>
          ))}
        </ul>
      )}
      {message.attachments.length > 0 && (
        <div className="flex flex-wrap justify-end gap-2">
          {message.attachments.map((attachment) =>
            IMAGE_KINDS.has(attachment.kind) && attachment.url
              ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    key={attachment.fileId}
                    src={attachment.url}
                    alt={attachment.filename}
                    className="h-24 w-24 rounded-xl border border-line/10 object-cover"
                  />
                )
              : (
                  <a
                    key={attachment.fileId}
                    href={attachment.url ?? undefined}
                    className="inline-flex items-center gap-2 rounded-xl border border-line/15 bg-surface px-3 py-2 text-sm text-content-strong"
                  >
                    <FileText className="h-4 w-4" aria-hidden />
                    {attachment.filename}
                  </a>
                ),
          )}
        </div>
      )}
      {message.text && (
        <p
          className={cn(
            "max-w-[min(42rem,90%)] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-base leading-relaxed md:text-sm",
            isUser ? "bg-brand-600 text-white" : "border border-line/[0.08] bg-surface text-content-strong shadow-card",
          )}
        >
          {message.text}
        </p>
      )}
    </li>
  );
}

export function ThinkingBubble() {
  return (
    <li className="flex items-center gap-2 text-sm text-content-muted" role="status">
      <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
      El asistente está trabajando…
    </li>
  );
}
