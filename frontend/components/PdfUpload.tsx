"use client";

import { useState } from "react";
import { uploadPdf } from "@/services/api";
import type { UploadResponse } from "@/types/chat";

interface PdfUploadProps {
  onUploaded: (doc: UploadResponse) => void;
  activeDoc: UploadResponse | null;
}

export default function PdfUpload({ onUploaded, activeDoc }: PdfUploadProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setError(null);
    const file = event.target.files?.[0] ?? null;
    setSelectedFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError("Please select a PDF file first.");
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const result = await uploadPdf(selectedFile);
      onUploaded(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-lg font-semibold text-slate-900">1. Upload a PDF</h2>
      <p className="mt-1 text-sm text-slate-600">
        Your PDF is validated, extracted page by page, chunked, embedded, and
        indexed in ChromaDB.
      </p>

      <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center">
        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleFileChange}
          disabled={isUploading}
          className="block w-full text-sm text-slate-700 file:mr-4 file:rounded-md file:border-0 file:bg-slate-100 file:px-4 file:py-2 file:text-sm file:font-medium file:text-slate-800 hover:file:bg-slate-200"
        />
        <button
          type="button"
          onClick={handleUpload}
          disabled={isUploading || !selectedFile}
          className="shrink-0 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-300"
        >
          {isUploading ? "Processing PDF..." : "Upload & Index"}
        </button>
      </div>

      {error && (
        <div className="mt-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </div>
      )}

      {activeDoc && (
        <div className="mt-4 rounded-md border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-900">
          <p className="font-medium">Ready: {activeDoc.filename}</p>
          <p className="text-xs text-emerald-800">
            Pages: {activeDoc.total_pages} · Chunks indexed:{" "}
            {activeDoc.total_chunks} · ID: {activeDoc.document_id}
          </p>
        </div>
      )}
    </section>
  );
}
