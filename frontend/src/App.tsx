import { useState, useEffect, useRef } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatArea } from './components/ChatArea';
import { ChatInput } from './components/ChatInput';
import { useChat } from './hooks/useChat';
import { useConversations } from './hooks/useConversations';
import { getConversation } from './services/api';

function App() {
  const [currentConversationId, setCurrentConversationId] = useState<
    string | null
  >(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const needsRefreshRef = useRef<boolean>(false);
  const { conversations, loading, refreshConversations, deleteConversation } = useConversations();
  const {
    messages,
    conversationId,
    isStreaming,
    streamingContent,
    error,
    sendMessage,
    setConversation,
    clearMessages,
  } = useChat();

  // Track previous conversationId from useChat hook to detect new conversations
  const prevConversationIdRef = useRef<string | null>(null);

  // Sync conversationId with currentConversationId and detect new conversations
  useEffect(() => {
    if (conversationId && conversationId !== currentConversationId) {
      // Detect if this is a new conversation (conversationId changed from null to non-null)
      const wasNewConversation = prevConversationIdRef.current === null && conversationId !== null;
      setCurrentConversationId(conversationId);
      
      // If this is a new conversation, mark for refresh when streaming completes
      if (wasNewConversation) {
        needsRefreshRef.current = true;
      }
    }
    // Update the ref to track the current conversationId from the hook
    prevConversationIdRef.current = conversationId;
  }, [conversationId, currentConversationId]);

  // Refresh conversations list when streaming completes for a new conversation
  useEffect(() => {
    if (!isStreaming && needsRefreshRef.current && conversationId) {
      // Reset the flag
      needsRefreshRef.current = false;
      
      // Add a delay to ensure backend has saved the conversation
      // The conversation is saved after the done chunk is sent, so we need to wait
      const timeoutId = setTimeout(() => {
        refreshConversations();
      }, 1000);
      return () => clearTimeout(timeoutId);
    }
  }, [isStreaming, conversationId, refreshConversations]);

  const handleNewChat = () => {
    clearMessages();
    setCurrentConversationId(null);
    needsRefreshRef.current = false;
    prevConversationIdRef.current = null;
  };

  const handleSelectConversation = async (convId: string) => {
    if (convId === currentConversationId) {
      return;
    }

    setCurrentConversationId(convId);
    try {
      const conversation = await getConversation(convId);
      if (conversation) {
        setConversation(convId, conversation.messages);
      }
    } catch (err) {
      console.error('Failed to load conversation:', err);
    }
  };

  const handleSendMessage = async (message: string) => {
    await sendMessage(message);
  };

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      {sidebarOpen && (
        <div className="hidden md:block">
          <Sidebar
            currentConversationId={currentConversationId}
            conversations={conversations}
            loading={loading}
            onNewChat={handleNewChat}
            onSelectConversation={handleSelectConversation}
            onDeleteConversation={deleteConversation}
          />
        </div>
      )}

      {/* Mobile sidebar toggle */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="md:hidden fixed top-4 left-4 z-50 p-2 bg-chat-sidebar rounded-lg text-gray-300 hover:bg-gray-700"
      >
        <svg
          className="w-6 h-6"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M4 6h16M4 12h16M4 18h16"
          />
        </svg>
      </button>

      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div className="md:hidden fixed inset-0 z-40">
          <div
            className="absolute inset-0 bg-black bg-opacity-50"
            onClick={() => setSidebarOpen(false)}
          />
          <div className="absolute left-0 top-0 bottom-0 w-64 z-50">
            <Sidebar
              currentConversationId={currentConversationId}
              conversations={conversations}
              loading={loading}
              onNewChat={handleNewChat}
              onSelectConversation={(id) => {
                handleSelectConversation(id);
                setSidebarOpen(false);
              }}
              onDeleteConversation={deleteConversation}
            />
          </div>
        </div>
      )}

      {/* Main chat area */}
      <div className="flex-1 flex flex-col min-w-0">
        <ChatArea
          messages={messages}
          streamingContent={streamingContent}
          isStreaming={isStreaming}
        />
        {error && (
          <div className="bg-red-900 text-red-100 px-4 py-2 text-sm">
            Error: {error.message}
          </div>
        )}
        <ChatInput
          onSend={handleSendMessage}
          disabled={isStreaming}
        />
      </div>
    </div>
  );
}

export default App;
