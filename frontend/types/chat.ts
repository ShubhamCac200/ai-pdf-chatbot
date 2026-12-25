export interface UploadResponse {
  message: string;
  document_id: string;
  filename: string;
  size_bytes: number;
  total_pages: number;
  empty_pages: number[];
  total_chunks: number;
}

export interface SourceReference {
  page_number: number;
  chunk_id: string;
}

export interface RetrievedChunk {
  chunk_id: string;
  document_id: string;
  page_number: number;
  text: string;
  distance: number;
}

export interface AskResponse {
  answer: string;
  sources: SourceReference[];
  retrieved_context?: RetrievedChunk[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceReference[];
  retrievedContext?: RetrievedChunk[];
}

export interface ApiError {
  error?: string;
  message?: string;
}
