"use client";

import * as React from "react";
import {
  ArrowUp,
  History,
  Menu,
  Sparkles,
  SquarePen,
} from "lucide-react";
import { createResearch, listResearch } from "@/lib/api/client";
import { formatApiError } from "@/lib/api/errors";
import type { ResearchResponse } from "@/types/api";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  meta?: string;
  isError?: boolean;
}

const suggestedPrompts = [
  "What are the main impacts of climate change on coastal cities?",
  "Compare the leading approaches to grid-scale energy storage.",
  "Summarize recent advances in reusable rocket technology.",
  "How do AI agents improve fact-checking in research?",
];

let messageCounter = 0;

function nextId(prefix: string) {
  messageCounter += 1;
  return `${prefix}-${messageCounter}`;
}

export default function HomePage() {
  const [messages, setMessages] = React.useState<ChatMessage[]>([]);
  const [input, setInput] = React.useState("");
  const [isSending, setIsSending] = React.useState(false);
  const [sidebarOpen, setSidebarOpen] = React.useState(false);
  const [recent, setRecent] = React.useState<ResearchResponse[]>([]);
  const bottomRef = React.useRef<HTMLDivElement | null>(null);
  const textareaRef = React.useRef<HTMLTextAreaElement | null>(null);

  const loadRecent = React.useCallback(() => {
    listResearch({ page: 1, page_size: 20 })
      .then((res) => setRecent(res.items ?? []))
      .catch(() => {
        // Sidebar history is optional; keep the chat usable if it fails.
      });
  }, []);

  React.useEffect(() => {
    loadRecent();
  }, [loadRecent]);

  React.useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isSending]);

  React.useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 180)}px`;
  }, [input]);

  const startNewChat = () => {
    setMessages([]);
    setInput("");
    setSidebarOpen(false);
    textareaRef.current?.focus();
  };

  const submitQuery = async (raw: string) => {
    const query = raw.trim();
    if (!query || isSending) return;

    setInput("");
    setMessages((prev) => [
      ...prev,
      { id: nextId("user"), role: "user", content: query },
    ]);
    setIsSending(true);

    try {
      const result = await createResearch({
        query,
        title: query.slice(0, 80),
      });
      setMessages((prev) => [
        ...prev,
        {
          id: nextId("assistant"),
          role: "assistant",
          content: `I started a research run for "${result.title}".`,
          meta: `Status: ${result.status} · ID: ${result.id}`,
        },
      ]);
      loadRecent();
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          id: nextId("assistant"),
          role: "assistant",
          content: `I could not start that research run. ${formatApiError(error)}`,
          isError: true,
        },
      ]);
    } finally {
      setIsSending(false);
    }
  };

  const hasMessages = messages.length > 0;
  const chatTitle = hasMessages
    ? messages[0].content.slice(0, 40) + (messages[0].content.length > 40 ? "…" : "")
    : "Research Assistant";

  return (
    <div className="flex h-screen w-full overflow-hidden bg-[#212121] text-[#ececec]">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-[260px] flex-col bg-[#171717] transition-transform duration-200 md:static md:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-14 items-center px-3">
          <div className="flex items-center gap-2.5 px-2">
            <Sparkles className="h-5 w-5 text-[#ececec]" />
            <span className="text-sm font-semibold text-[#ececec]">
              Research Agent
            </span>
          </div>
        </div>

        <div className="px-2 pb-2">
          <button
            type="button"
            onClick={startNewChat}
            className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm text-[#ececec] hover:bg-white/10"
          >
            <SquarePen className="h-[18px] w-[18px]" />
            New chat
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-2 pb-2">
          <p className="px-2.5 pb-1 pt-2 text-xs font-medium text-[#b4b4b4]">
            Recent research
          </p>
          {recent.length === 0 ? (
            <p className="px-2.5 py-2 text-sm text-[#8f8f8f]">No research yet</p>
          ) : (
            <ul className="space-y-0.5">
              {recent.slice(0, 12).map((item) => (
                <li key={item.id}>
                  <div className="flex items-center gap-2.5 truncate rounded-lg px-2.5 py-2 text-sm text-[#ececec] hover:bg-white/10">
                    <History className="h-[18px] w-[18px] flex-shrink-0 text-[#b4b4b4]" />
                    <span className="truncate">{item.title ?? item.query}</span>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="border-t border-white/10 p-2">
          <div className="flex items-center gap-2.5 rounded-lg px-2.5 py-2">
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-teal-400 to-emerald-600 text-xs font-semibold text-white">
              PU
            </div>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium text-[#ececec]">
                Preview User
              </p>
              <p className="truncate text-xs text-[#b4b4b4]">Local session</p>
            </div>
          </div>
        </div>
      </aside>

      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/50 md:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Main chat area */}
      <div className="flex min-w-0 flex-1 flex-col bg-[#212121]">
        <header className="flex h-14 flex-shrink-0 items-center px-3">
          <button
            type="button"
            onClick={() => setSidebarOpen(true)}
            className="flex h-9 w-9 items-center justify-center rounded-lg text-[#ececec] hover:bg-white/10 md:hidden"
            aria-label="Open sidebar"
          >
            <Menu className="h-5 w-5" />
          </button>
          <div className="flex items-center gap-1.5 px-2 py-1.5 text-[15px] font-medium text-[#ececec]">
            <Sparkles className="h-[18px] w-[18px]" />
            <span className="max-w-[260px] truncate">{chatTitle}</span>
          </div>
        </header>

        {!hasMessages ? (
          <div className="flex flex-1 flex-col items-center justify-center px-4 pb-20">
            <h1 className="mb-8 text-2xl font-semibold tracking-tight text-[#ececec] sm:text-[28px]">
              What can I help with?
            </h1>

            <Composer
              input={input}
              setInput={setInput}
              isSending={isSending}
              onSubmit={() => submitQuery(input)}
              textareaRef={textareaRef}
            />

            <div className="mt-4 flex max-w-2xl flex-wrap justify-center gap-2">
              {suggestedPrompts.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => submitQuery(prompt)}
                  className="rounded-2xl border border-white/10 bg-[#2f2f2f]/60 px-3 py-2 text-left text-sm text-[#ececec] hover:bg-white/10"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto">
              <div className="mx-auto w-full max-w-3xl px-4 py-6 sm:px-6">
                <div className="space-y-7">
                  {messages.map((message) =>
                    message.role === "user" ? (
                      <div key={message.id} className="flex justify-end">
                        <div className="max-w-[80%] rounded-3xl bg-[#2f2f2f] px-5 py-2.5 text-[15px] leading-7 text-[#ececec] max-sm:max-w-[90%]">
                          <p className="whitespace-pre-wrap">{message.content}</p>
                        </div>
                      </div>
                    ) : (
                      <div key={message.id} className="min-w-0 flex-1 text-[15px] leading-7 text-[#ececec]">
                        <p className="whitespace-pre-wrap">{message.content}</p>
                        {message.meta && (
                          <p className="mt-1 font-mono text-xs text-[#b4b4b4]">
                            {message.meta}
                          </p>
                        )}
                      </div>
                    ),
                  )}

                  {isSending && (
                    <div className="flex items-center gap-1.5 pt-1">
                      <span className="h-2 w-2 animate-bounce rounded-full bg-[#ececec]/70" />
                      <span className="h-2 w-2 animate-bounce rounded-full bg-[#ececec]/50 [animation-delay:0.15s]" />
                      <span className="h-2 w-2 animate-bounce rounded-full bg-[#ececec]/30 [animation-delay:0.3s]" />
                    </div>
                  )}
                  <div ref={bottomRef} />
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-t from-[#212121] via-[#212121] to-transparent px-4 pb-3 pt-2 sm:px-6">
              <div className="mx-auto w-full max-w-3xl">
                <Composer
                  input={input}
                  setInput={setInput}
                  isSending={isSending}
                  onSubmit={() => submitQuery(input)}
                  textareaRef={textareaRef}
                />
                <p className="mt-2 text-center text-xs text-[#b4b4b4]">
                  Research Assistant can make mistakes. Check important info.
                </p>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function Composer({
  input,
  setInput,
  isSending,
  onSubmit,
  textareaRef,
}: {
  input: string;
  setInput: (value: string) => void;
  isSending: boolean;
  onSubmit: () => void;
  textareaRef: React.RefObject<HTMLTextAreaElement | null>;
}) {
  const canSend = !!input.trim() && !isSending;

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
      className="mx-auto w-full max-w-2xl rounded-[28px] border border-white/15 bg-[#303030] px-3 py-2.5 shadow-lg focus-within:border-white/30"
    >
      <div className="flex items-end gap-2">
        <textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              onSubmit();
            }
          }}
          rows={1}
          placeholder="Type your research question here..."
          aria-label="Research question"
          className="min-h-[40px] flex-1 resize-none rounded-xl bg-[#3a3a3a] px-4 py-2.5 text-[15px] leading-6 text-white placeholder:text-[#b4b4b4] focus:outline-none focus:ring-2 focus:ring-[#3b82f6]"
        />
        <button
          type="submit"
          disabled={!canSend}
          aria-label="Send question"
          className={`mb-0.5 flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-full transition-colors ${
            canSend
              ? "bg-[#3b82f6] text-white hover:bg-[#2563eb]"
              : "cursor-not-allowed bg-[#4a4a4a] text-[#8f8f8f]"
          }`}
        >
          <ArrowUp className="h-5 w-5" />
        </button>
      </div>
    </form>
  );
}
