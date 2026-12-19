"use client";

import { Bot } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { SecondarySidebarPortal } from "@/shared/lib/layout";
import { cn } from "@/shared/lib/utils";
import { Button, EmptyState, ErrorState, Modal, PageSkeleton } from "@/shared/ui";
import { SidebarToggleIcon } from "@/shared/ui/icons";
import type {
  AssistantConversation,
  AssistantConversationSummary,
  AssistantStatus,
} from "@/types";
import { buildMessageForm, canSendMessage } from "../lib/build-message-form";
import { AssistantComposer } from "./AssistantComposer";
import { ConversationsSidebar } from "./ConversationsSidebar";
import { MessageBubble, ThinkingBubble } from "./MessageBubble";

const SUGGESTIONS = [
  "¿Cómo va el avance de la obra?",
  "¿Qué partidas están atrasadas?",
  "¿Qué evidencias están pendientes de revisión?",
];

export function AssistantView() {
  const api = useApi();
  const [conversation, setConversation] = useState<AssistantConversation | null>(null);
  const [conversations, setConversations] = useState<AssistantConversationSummary[]>([]);
  const [text, setText] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isSidebarHidden, setIsSidebarHidden] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  const load = useCallback(async () => {
    const [status, list] = await Promise.all([
      api<AssistantStatus>("/assistant/status"),
      api<AssistantConversationSummary[]>("/assistant/conversations"),
    ]);
    return { status, list };
  }, [api]);
  const { data, error: loadError, isLoading, reload } = useAsyncData(load);

  useEffect(() => {
    if (data)
      setConversations(data.list);
  }, [data]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [conversation, isSending]);

  async function openConversation(conversationId: string) {
    setError(null);
    try {
      setConversation(await api<AssistantConversation>(`/assistant/conversations/${encodeURIComponent(conversationId)}`));
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  async function send(messageText: string) {
    if (!canSendMessage(messageText, files, isSending))
      return;
    setIsSending(true);
    setError(null);
    try {
      const updated = await api<AssistantConversation>("/assistant/messages", {
        method: "POST",
        body: buildMessageForm(messageText, files, conversation?.id ?? null),
      });
      setConversation(updated);
      setText("");
      setFiles([]);
      setConversations((current) => [updated, ...current.filter((item) => item.id !== updated.id)]);
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSending(false);
    }
  }

  if (isLoading && !data)
    return <PageSkeleton />;
  if (loadError)
    return <ErrorState message={loadError} onRetry={reload} />;
  if (!data)
    return null;

  function handleSelectConversation(conversationId: string) {
    setIsHistoryOpen(false);
    void openConversation(conversationId);
  }

  function handleNewConversation() {
    setIsHistoryOpen(false);
    setConversation(null);
  }

  const sidebarProps = {
    conversations,
    selectedConversationId: conversation?.id ?? null,
    onSelect: handleSelectConversation,
    onNew: handleNewConversation,
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-4 px-4 py-4 md:px-6">
      {!isSidebarHidden && (
        <SecondarySidebarPortal>
          <ConversationsSidebar {...sidebarProps} onCollapse={() => setIsSidebarHidden(true)} />
        </SecondarySidebarPortal>
      )}
      <Modal isOpen={isHistoryOpen} title="Conversaciones" onClose={() => setIsHistoryOpen(false)}>
        <ConversationsSidebar {...sidebarProps} isEmbedded onCollapse={() => setIsHistoryOpen(false)} />
      </Modal>
      <div className={cn("items-center gap-2", isSidebarHidden ? "flex" : "flex md:hidden")}>
        <button
          type="button"
          onClick={() => setIsHistoryOpen(true)}
          aria-label="Abrir el panel de conversaciones"
          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:hidden"
        >
          <SidebarToggleIcon className="h-[18px] w-[18px]" />
        </button>
        {isSidebarHidden && (
          <button
            type="button"
            onClick={() => setIsSidebarHidden(false)}
            aria-label="Mostrar el panel de conversaciones"
            className="hidden h-11 w-11 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:flex"
          >
            <SidebarToggleIcon className="h-[18px] w-[18px]" />
          </button>
        )}
      </div>
      {!data.status.isAvailable && (
        <p role="status" className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-base text-amber-900 md:text-sm">
          El asistente no está configurado en este servidor. Puedes escribir, pero no recibirás respuestas del modelo.
        </p>
      )}
      <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-4">
        <div className="flex-1">
          {!conversation && !isSending
            ? (
                <div className="flex flex-col items-center gap-4 pt-6 md:pt-12">
                  <EmptyState icon={Bot} title="¿En qué te ayudo?" message="Puedes adjuntar fotos, PDF o planos DWG y DXF." />
                  <div className="flex flex-wrap justify-center gap-2">
                    {SUGGESTIONS.map((suggestion) => (
                      <Button key={suggestion} variant="secondary" size="sm" onClick={() => void send(suggestion)}>
                        {suggestion}
                      </Button>
                    ))}
                  </div>
                </div>
              )
            : (
                <ol className="flex flex-col gap-4" aria-live="polite">
                  {conversation?.messages.map((message) => <MessageBubble key={message.id} message={message} />)}
                  {isSending && <ThinkingBubble />}
                </ol>
              )}
          <div ref={endRef} />
        </div>
        <div className="sticky bottom-[calc(5rem+env(safe-area-inset-bottom))] bg-gradient-to-t from-canvas from-70% to-transparent pt-4 md:bottom-0 md:pb-4">
          <AssistantComposer
            text={text}
            files={files}
            error={error}
            canSend={canSendMessage(text, files, isSending)}
            onTextChange={setText}
            onFilesChange={setFiles}
            onSubmit={() => void send(text)}
          />
        </div>
      </div>
    </div>
  );
}
