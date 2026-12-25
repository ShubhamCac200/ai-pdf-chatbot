"use client";

import { useState } from "react";
import { askQuestion } from "@/services/api";
import type { ChatMessage } from "@/types/chat";

interface ChatPanelProps {
  documentId: string | null;
}

export default function ChatPanel({ documentId }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [isAsking, setIsAsking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!documentId) {
      setError("Upload a PDF before asking questions.");
      return;
    }

    const trimmed = question.trim();
    if (!trimmed) return;

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: trimmed,
    };

    setMessages((prev) => [...prev, userMessage]);
    setQuestion("");
    setError(null);
    setIsAsking(true);

    try {
      const response = await askQuestion(documentId, trimmed);
      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        retrievedContext: response.retrieved_context,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get an answer.");
    } finally {
      setIsAsking(false);
    }
  };

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-lg font-semibold text-slate-900">
        2. Ask Questions
      </h2>
      <p className="mt-1 text-sm text-slate-600">
        Answers are grounded only in the retrieved PDF chunks and show source
        page numbers.
      </p>

      <div className="mt-4 max-h-96 space-y-4 overflow-y-auto rounded-md border border-slate-100 bg-slate-50 p-4">
        {messages.length === 0 && (
          <p className="text-sm text-slate-500">
            {documentId
              ? "Document indexed. Ask your first question below."
              : "Upload a PDF above to start chatting."}
          </p>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`rounded-md p-3 text-sm ${
              msg.role === "user"
                ? "ml-8 bg-blue-600 text-white"
                : "mr-8 border border-slate-200 bg-white text-slate-900"
            }`}
          >
            <p className="whitespace-pre-wrap">{msg.content}</p>

            {msg.sources && msg.sources.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-2 border-t border-slate-100 pt-2 text-xs text-slate-600">
                <span className="font-medium">Sources:</span>
                {msg.sources.map((src) => (
                  <span
                    key={src.chunk_id}
                    className="rounded bg-slate-100 px-2 py-0.5 text-slate-700"
                  >
                    Page {src.page_number}
                  </span>
                ))}
              </div>
            )}

            {msg.retrievedContext && msg.retrievedContext.length > 0 && (
              <details className="mt-2 border-t border-slate-100 pt-2 text-xs text-slate-600">
                <summary className="cursor-pointer font-medium hover:text-slate-900">
                  Show retrieved context ({msg.retrievedContext.length} chunks)
                </summary>
                <div className="mt-2 space-y-2">
                  {msg.retrievedContext.map((chunk) => (
                    <div
                      key={chunk.chunk_id}
                      className="rounded border border-slate-200 bg-slate-50 p-2"
                    >
                      <p className="font-medium text-slate-700">
                        Page {chunk.page_number} · distance: {chunk.distance}
                      </p>
                      <p className="mt-1 whitespace-pre-wrap text-slate-600">
                        {chunk.text}
                      </p>
                    </div>
                  ))}
                </div>
              </details>
            )}
          </div>
        ))}

        {isAsking && (
          <p className="text-sm italic text-slate-500">
            Retrieving context and generating answer...
          </p>
        )}
      </div>

      {error && (
        <div className="mt-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="mt-4 flex gap-2">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about the uploaded PDF..."
          disabled={!documentId || isAsking}
          className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-blue-500 focus:outline-none disabled:bg-slate-100"
        />
        <button
          type="submit"
          disabled={!documentId || isAsking || !question.trim()}
          className="shrink-0 rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          Ask
        </button>
      </form>
    </section>
  );
}
