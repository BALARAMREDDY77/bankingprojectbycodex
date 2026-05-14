import { apiClient } from "@/services/http";

export async function uploadDocument(file: File, documentType: string) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("document_type", documentType);
  return apiClient.post("/documents/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
}

export async function streamAssistantResponse(
  message: string,
  onChunk: (chunk: string) => void,
  signal?: AbortSignal,
) {
  const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/orchestration/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      workflow_name: "banking_agent_review",
      payload: { question: message },
      context: { language_code: "en" },
      stream: true,
    }),
    signal,
  });

  const reader = response.body?.getReader();
  if (!reader) return;
  const decoder = new TextDecoder();
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    onChunk(decoder.decode(value));
  }
}
