import type {
  QueryRequest,
  QueryResponse,
  ConversationListResponse,
  ConversationDetail,
  StreamChunk,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'ApiError';
  }
}

async function fetchJson<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    throw new ApiError(
      response.status,
      `API error: ${response.statusText}`
    );
  }

  return response.json();
}

export async function sendMessage(
  query: string,
  conversationId: string | null = null
): Promise<QueryResponse> {
  const request: QueryRequest = {
    query,
    conversation_id: conversationId,
  };

  return fetchJson<QueryResponse>('/api/query', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function getConversations(): Promise<ConversationListResponse> {
  return fetchJson<ConversationListResponse>('/api/conversations');
}

export async function getConversation(
  conversationId: string
): Promise<ConversationDetail> {
  return fetchJson<ConversationDetail>(`/api/conversations/${conversationId}`);
}

export async function deleteConversation(
  conversationId: string
): Promise<void> {
  await fetchJson(`/api/conversations/${conversationId}`, {
    method: 'DELETE',
  });
}

export function streamMessage(
  query: string,
  conversationId: string | null,
  onChunk: (chunk: StreamChunk) => void,
  onError?: (error: Error) => void,
  onComplete?: (conversationId: string | null) => void
): () => void {
  const request: QueryRequest = {
    query,
    conversation_id: conversationId,
  };

  // Use fetch with ReadableStream for POST requests with SSE
  let abortController: AbortController | null = null;
  let conversationIdFromStream: string | null = conversationId;

  const cleanup = () => {
    if (abortController) {
      abortController.abort();
    }
  };

  (async () => {
    abortController = new AbortController();
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/query/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
        signal: abortController.signal,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('No response body');
      }

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();

        if (done) {
          break;
        }

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6)) as StreamChunk;
              
              if (data.conversation_id) {
                conversationIdFromStream = data.conversation_id;
              }

              onChunk(data);

              if (data.done) {
                if (onComplete) {
                  onComplete(conversationIdFromStream);
                }
                return;
              }

              if (data.error) {
                throw new Error(data.error);
              }
            } catch (e) {
              if (onError) {
                onError(e as Error);
              }
            }
          }
        }
      }
    } catch (error) {
      if (error instanceof Error && error.name !== 'AbortError') {
        if (onError) {
          onError(error);
        }
      }
    }
  })();

  return cleanup;
}
