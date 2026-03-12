import { User, Activity } from 'lucide-react';
import { clsx } from 'clsx';
import { ChatMessage } from '@/store/chatStore';
import ResultTabs from './ResultTabs';

interface MessageBubbleProps {
  message: ChatMessage;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <div
      className={clsx(
        'group relative flex gap-4 px-4 py-6 md:px-8',
        isUser ? 'bg-white' : 'bg-gray-50/50'
      )}
    >
      {/* Avatar */}
      <div className="flex shrink-0 pt-1">
        <div
          className={clsx(
            'flex h-8 w-8 items-center justify-center rounded-md border text-white shadow-sm',
            isUser ? 'bg-indigo-600 border-indigo-700' : 'bg-primary border-primary'
          )}
        >
          {isUser ? <User size={18} /> : <Activity size={18} />}
        </div>
      </div>

      {/* Content Area */}
      <div className="flex w-full min-w-0 flex-col gap-3 pt-1 text-sm text-gray-800">
        <div className="font-semibold text-gray-900">
          {isUser ? 'You' : 'MetricMind'}
        </div>
        
        {/* Main textual content */}
        {message.isLoading ? (
          <div className="flex items-center gap-2 text-gray-500">
            <div className="flex gap-1">
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-gray-400" style={{ animationDelay: '0ms' }} />
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-gray-400" style={{ animationDelay: '150ms' }} />
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-gray-400" style={{ animationDelay: '300ms' }} />
            </div>
            <span>Analyzing request...</span>
          </div>
        ) : (
          <div className="prose prose-sm prose-gray max-w-none break-words whitespace-pre-wrap leading-relaxed">
            {message.content}
          </div>
        )}

        {/* Display rich response tabs if assistant returned data */}
        {!isUser && !message.isLoading && message.response && (
          <div className="mt-4 overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm ring-1 ring-gray-900/5">
            <ResultTabs response={message.response} />
          </div>
        )}
      </div>
    </div>
  );
}
