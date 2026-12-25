"use client";

import { useState } from "react";
import PdfUpload from "@/components/PdfUpload";
import ChatPanel from "@/components/ChatPanel";
import type { UploadResponse } from "@/types/chat";

export default function HomePage() {
  const [activeDoc, setActiveDoc] = useState<UploadResponse | null>(null);

  return (
    <main className="mx-auto max-w-3xl space-y-6 px-4 py-10">
      <header>
        <h1 className="text-2xl font-bold text-slate-900">
          AI PDF Chatbot (RAG From Scratch)
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Upload a PDF, then ask grounded questions with source page citations.
        </p>
      </header>

      <PdfUpload activeDoc={activeDoc} onUploaded={setActiveDoc} />
      <ChatPanel documentId={activeDoc?.document_id ?? null} />
    </main>
  );
}
