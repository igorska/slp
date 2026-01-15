import { useState, useCallback, useRef } from 'react';
import { streamMessage } from '../services/api';
import type { Message, StreamChunk } from '../types';

export function useChat(initialConversationId: string | null = null) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(
    initialConversationId
  );
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [streamingContent, setStreamingContent] = useState('');
  const abortControllerRef = useRef<(() => void) | null>(null);

  const sendMessage = useCallback(
    async (query: string) => {
      if (isStreaming) {
        return;
      }

      // Add user message
      const userMessage: Message = {
        role: 'human',
        content: query,
      };
      setMessages((prev) => [...prev, userMessage]);
      setIsStreaming(true);
      setError(null);
      setStreamingContent('');

      // Initialize assistant message placeholder
      let currentContent = '';
      let hasReceivedRealContent = false;

      const cleanup = streamMessage(
        query,
        conversationId,
        (chunk: StreamChunk) => {
          if (chunk.content) {
            // Filter out "Processing..." from final content but show it during streaming
            const isProcessingMessage = chunk.content.trim() === 'Processing...';
            
            if (!isProcessingMessage) {
              // Once we receive real content, start accumulating
              hasReceivedRealContent = true;
              currentContent += chunk.content;
              setStreamingContent(currentContent);
            } else if (!hasReceivedRealContent) {
              // Only show "Processing..." if we haven't received real content yet
              setStreamingContent(chunk.content);
            }
            // If we've already received real content, ignore "Processing..." chunks
          }

          if (chunk.done) {
            setIsStreaming(false);
            setStreamingContent('');

            // Add final assistant message (Processing... already filtered out)
            if (currentContent) {
              const assistantMessage: Message = {
                role: 'ai',
                content: currentContent,
              };
              setMessages((prev) => [...prev, assistantMessage]);
            }

            if (chunk.conversation_id) {
              setConversationId(chunk.conversation_id);
            }
          }

          if (chunk.error) {
            setIsStreaming(false);
            setError(new Error(chunk.error));
            setStreamingContent('');
          }
        },
        (err: Error) => {
          setIsStreaming(false);
          setError(err);
          setStreamingContent('');
        },
        (convId: string | null) => {
          if (convId) {
            setConversationId(convId);
          }
        }
      );

      abortControllerRef.current = cleanup;
    },
    [conversationId, isStreaming, messages.length]
  );

  const stopStreaming = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current();
      abortControllerRef.current = null;
    }
    setIsStreaming(false);
    setStreamingContent('');
  }, []);

  const setConversation = useCallback(
    (convId: string | null, convMessages: Message[] = []) => {
      setConversationId(convId);
      setMessages(convMessages);
      setStreamingContent('');
      setIsStreaming(false);
      setError(null);
    },
    []
  );

  const clearMessages = useCallback(() => {
    setMessages([]);
    setConversationId(null);
    setStreamingContent('');
    setIsStreaming(false);
    setError(null);
  }, []);

  return {
    messages,
    conversationId,
    isStreaming,
    streamingContent,
    error,
    sendMessage,
    stopStreaming,
    setConversation,
    clearMessages,
  };
}
