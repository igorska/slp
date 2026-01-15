import type { ConversationListItem } from '../types';

interface SidebarProps {
  currentConversationId: string | null;
  conversations: ConversationListItem[];
  loading: boolean;
  onNewChat: () => void;
  onSelectConversation: (conversationId: string) => void;
  onDeleteConversation: (conversationId: string) => Promise<void>;
}

export function Sidebar({
  currentConversationId,
  conversations,
  loading,
  onNewChat,
  onSelectConversation,
  onDeleteConversation,
}: SidebarProps) {

  const handleDelete = async (
    e: React.MouseEvent,
    conversationId: string
  ) => {
    e.stopPropagation();
    if (confirm('Are you sure you want to delete this conversation?')) {
      try {
        await onDeleteConversation(conversationId);
        if (currentConversationId === conversationId) {
          onNewChat();
        }
      } catch (error) {
        console.error('Failed to delete conversation:', error);
      }
    }
  };

  return (
    <div className="flex flex-col h-full bg-chat-sidebar text-gray-300 w-64">
      <div className="p-4 border-b border-gray-700">
        <button
          onClick={onNewChat}
          className="w-full px-4 py-2 bg-transparent border border-gray-600 rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-2"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 4v16m8-8H4"
            />
          </svg>
          New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {loading ? (
          <div className="p-4 text-center text-gray-500">Loading...</div>
        ) : conversations.length === 0 ? (
          <div className="p-4 text-center text-gray-500 text-sm">
            No conversations yet
          </div>
        ) : (
          <div className="p-2">
            {conversations.map((conv) => (
              <div
                key={conv.conversation_id}
                onClick={() => onSelectConversation(conv.conversation_id)}
                className={`group relative p-3 mb-1 rounded-lg cursor-pointer transition-colors ${
                  currentConversationId === conv.conversation_id
                    ? 'bg-gray-700'
                    : 'hover:bg-gray-800'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-medium text-white truncate">
                      {conv.title || 'New Conversation'}
                    </div>
                    {conv.preview && (
                      <div className="text-xs text-gray-400 mt-1 truncate">
                        {conv.preview}
                      </div>
                    )}
                  </div>
                  <button
                    onClick={(e) => handleDelete(e, conv.conversation_id)}
                    className="opacity-0 group-hover:opacity-100 ml-2 p-1 hover:bg-gray-600 rounded transition-opacity"
                    title="Delete conversation"
                  >
                    <svg
                      className="w-4 h-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                      />
                    </svg>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
