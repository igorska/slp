export interface Message {
  role: 'human' | 'ai' | 'user' | 'assistant' | string;
  content: string;
}

export interface ConversationListItem {
  conversation_id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
  preview: string | null;
}

export interface ConversationDetail {
  conversation_id: string;
  title: string | null;
  messages: Message[];
  created_at: string;
  updated_at: string;
}

export interface ConversationListResponse {
  conversations: ConversationListItem[];
}

export interface QueryRequest {
  query: string;
  conversation_id: string | null;
}

export interface QueryResponse {
  response: string;
  conversation_id: string;
  messages?: Message[];
}

export interface StreamChunk {
  content?: string;
  done?: boolean;
  error?: string;
  conversation_id?: string;
}
