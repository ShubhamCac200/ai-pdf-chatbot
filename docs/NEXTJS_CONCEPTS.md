# Next.js Frontend Concepts (Phase 9)

## Structure (`ai-pdf-chatbot/frontend/`)
- `types/chat.ts` — TypeScript interfaces mirroring the Flask JSON responses.
- `services/api.ts` — Native `fetch` helpers (`uploadPdf` with `FormData`, `askQuestion` with JSON).
- `components/PdfUpload.tsx` — File picker, upload loading state, processing status, error display.
- `components/ChatPanel.tsx` — Question form, chat history, answer display, source page badges, collapsible retrieved-context inspector.
- `app/page.tsx` — Holds the active `document_id` state and connects both components.

## Key Concepts
- **`"use client"`**: Required for components that use React state (`useState`), events (`onChange`, `onSubmit`), or browser APIs (`FormData`).
- **`FormData` without manual `Content-Type`**: When sending a `File` via `fetch`, leaving out the `Content-Type` header lets the browser automatically attach the required `multipart/form-data; boundary=...` header.
- **Lifting state up**: `activeDoc` lives in `app/page.tsx` so `PdfUpload` can update it and `ChatPanel` can read `activeDoc.document_id`.
- **Port `3003`**: Matches `CORS_ORIGINS=http://localhost:3003` in `backend/.env`.
