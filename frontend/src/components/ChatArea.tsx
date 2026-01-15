import { useEffect, useRef } from 'react';
import { MessageBubble } from './MessageBubble';
import { MarkdownContent } from './MarkdownContent';
import type { Message } from '../types';

interface ChatAreaProps {
  messages: Message[];
  streamingContent: string;
  isStreaming: boolean;
}

export function ChatArea({
  messages,
  streamingContent,
  isStreaming,
}: ChatAreaProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamingContent]);

  return (
    <div className="flex-1 overflow-y-auto bg-chat-bg">
      {messages.length === 0 && !isStreaming && (
        <div className="flex items-center justify-center h-full">
          <div className="text-center text-gray-400">
            <h2 className="text-2xl font-semibold mb-2">
              NHTSA Vehicle Defect Analysis
            </h2>
            <p className="text-sm">
              Ask me about vehicle defects, recalls, and complaint patterns
            </p>
          </div>
        </div>
      )}

      {messages.map((message, index) => (
        <MessageBubble key={index} message={message} />
      ))}

      {isStreaming && streamingContent && (
        <div className="flex gap-4 p-4 bg-chat-assistant">
          <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-chat-user text-white font-semibold">
            AI
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2">
              <div className="flex-1 max-w-none">
                <MarkdownContent content={streamingContent} key={streamingContent.length} />
                <span className="inline-block w-2 h-5 bg-gray-400 animate-pulse ml-1" />
              </div>
            </div>
          </div>
        </div>
      )}

      <div ref={messagesEndRef} />
    </div>
  );
}
