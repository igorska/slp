import { useState, useEffect, useCallback } from 'react';
import {
  getConversations,
  getConversation,
  deleteConversation as deleteConv,
} from '../services/api';
import type { ConversationListItem, ConversationDetail } from '../types';

export function useConversations() {
  const [conversations, setConversations] = useState<ConversationListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  const fetchConversations = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await getConversations();
      setConversations(response.conversations);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  const loadConversation = useCallback(
    async (conversationId: string): Promise<ConversationDetail | null> => {
      try {
        const conversation = await getConversation(conversationId);
        return conversation;
      } catch (err) {
        setError(err as Error);
        return null;
      }
    },
    []
  );

  const deleteConversation = useCallback(
    async (conversationId: string) => {
      try {
        await deleteConv(conversationId);
        setConversations((prev) =>
          prev.filter((conv) => conv.conversation_id !== conversationId)
        );
      } catch (err) {
        setError(err as Error);
        throw err;
      }
    },
    []
  );

  const refreshConversations = useCallback(() => {
    fetchConversations();
  }, [fetchConversations]);

  return {
    conversations,
    loading,
    error,
    loadConversation,
    deleteConversation,
    refreshConversations,
  };
}
