"use client";

import { Plus } from "lucide-react";
import { useMemo, useState } from "react";

import { cn } from "@/shared/lib/utils";
import { SecondarySidebarPanel } from "@/shared/ui";
import type { AssistantConversationSummary } from "@/types";

import { filterConversations } from "../lib/filter-conversations";

interface ConversationsSidebarProps {
  conversations: AssistantConversationSummary[];
  selectedConversationId: string | null;
  isEmbedded?: boolean;
  onSelect: (conversationId: string) => void;
  onNew: () => void;
  onCollapse: () => void;
}

export function ConversationsSidebar({
  conversations,
  selectedConversationId,
  isEmbedded = false,
  onSelect,
  onNew,
  onCollapse,
}: ConversationsSidebarProps) {
  const [query, setQuery] = useState("");
  const visibleConversations = useMemo(
    () => filterConversations(conversations, query),
    [conversations, query],
  );

  return (
    <SecondarySidebarPanel
      label="Conversaciones del asistente"
      title="Conversaciones"
      collapseLabel="Ocultar el panel de conversaciones"
      searchValue={query}
      searchPlaceholder="Buscar conversación…"
      isEmbedded={isEmbedded}
      onSearchChange={setQuery}
      onCollapse={onCollapse}
    >
      <div className="flex items-center justify-between px-1">
        <p className="text-sm font-semibold uppercase tracking-[0.08em] text-content-faint">
          Historial
        </p>
        <button
          type="button"
          onClick={onNew}
          aria-label="Nueva conversación"
          className="flex h-11 w-11 items-center justify-center rounded-lg text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:h-9 md:w-9"
        >
          <Plus className="h-5 w-5" aria-hidden />
        </button>
      </div>
      <nav aria-label="Historial de conversaciones" className="-mx-1 min-h-0 flex-1 overflow-y-auto px-1 pb-4">
        {visibleConversations.length === 0
          ? (
              <p className="px-2 py-6 text-center text-sm text-content-muted">
                {conversations.length === 0
                  ? "Aún no tienes conversaciones."
                  : "No encontramos conversaciones con ese texto."}
              </p>
            )
          : (
              <ul className="flex flex-col gap-0.5">
                {visibleConversations.map((conversation) => {
                  const isSelected = conversation.id === selectedConversationId;

                  return (
                    <li key={conversation.id}>
                      <button
                        type="button"
                        onClick={() => onSelect(conversation.id)}
                        aria-current={isSelected ? "true" : undefined}
                        className={cn(
                          "flex min-h-[44px] w-full items-center rounded-xl px-3 text-left text-base outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:text-sm",
                          isSelected
                            ? "bg-accent/15 font-semibold text-accent shadow-[inset_0_1px_0_0_rgb(var(--line)/0.08)]"
                            : "font-medium text-content-strong hover:bg-hover/[0.06]",
                        )}
                      >
                        <span className="truncate">{conversation.title}</span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
      </nav>
    </SecondarySidebarPanel>
  );
}
