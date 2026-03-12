import { useEffect, useRef } from 'react';
import { useChatStore } from '@/store/chatStore';
import { useSemanticStore } from '@/store/semanticStore';
import ChatInput from '@/components/chat/ChatInput';
import MessageBubble from '@/components/chat/MessageBubble';
import { Activity } from 'lucide-react';

export default function ChatPage() {
  const { messages, askQuestion, activeConnectionId, setActiveConnection } = useChatStore();
  const { connections, fetchConfig } = useSemanticStore();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchConfig();
  }, [fetchConfig]);

  // Set default connection if none selected
  useEffect(() => {
    if (connections.length > 0 && !activeConnectionId) {
      setActiveConnection(connections[0].id);
    }
  }, [connections, activeConnectionId, setActiveConnection]);

  // Auto-scroll to bottom of messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length, messages[messages.length - 1]?.isLoading]);

  const activeConnection = connections.find(c => c.id === activeConnectionId);

  return (
    <div className="flex h-full flex-col overflow-hidden rounded-2xl border bg-white shadow-sm">
      {/* Header Controls */}
      <div className="flex shrink-0 items-center justify-between border-b bg-gray-50/50 px-6 py-3">
        <div className="flex items-center gap-2 text-sm font-medium text-gray-700">
          <Activity size={16} className="text-primary" />
          MetricMind BI Agent
        </div>
        
        <div className="flex items-center gap-2">
          <label className="text-xs font-semibold text-gray-500">Database:</label>
          <select
            value={activeConnectionId || ''}
            onChange={(e) => setActiveConnection(Number(e.target.value))}
            className="rounded-md border-gray-300 bg-white py-1 pl-3 pr-8 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary shadow-sm"
          >
            {connections.length === 0 ? (
              <option value="" disabled>No connections available</option>
            ) : (
              connections.map(c => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))
            )}
          </select>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto bg-white">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center p-8 text-center text-gray-500">
            <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10 text-primary">
              <Activity size={32} />
            </div>
            <h3 className="mb-2 text-lg font-semibold text-gray-900">Welcome to MetricMind</h3>
            <p className="max-w-md text-sm leading-relaxed">
              I'm your governed BI Analyst. Ask me questions about your data in plain English.
              My answers are constrained by the Semantic Layer and Governance Policies.
            </p>
            <div className="mt-8 flex flex-wrap justify-center gap-2">
              <span className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600 border border-gray-200 cursor-pointer hover:bg-gray-200 transition-colors"
                onClick={() => askQuestion("What was the total revenue last month?")}>
                "What was the total revenue last month?"
              </span>
              <span className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600 border border-gray-200 cursor-pointer hover:bg-gray-200 transition-colors"
                onClick={() => askQuestion("Show me productivity by region")}>
                "Show me productivity by region"
              </span>
            </div>
          </div>
        ) : (
          <div className="flex flex-col">
            {messages.map((msg) => (
               <MessageBubble key={msg.id} message={msg} />
            ))}
            <div ref={messagesEndRef} className="h-4" />
          </div>
        )}
      </div>

      {/* Input Area */}
      <div className="shrink-0">
        <ChatInput 
          onSend={askQuestion} 
          disabled={!activeConnectionId || messages[messages.length - 1]?.isLoading} 
        />
        {!activeConnectionId && (
           <div className="bg-amber-50 px-4 py-2 text-center text-xs text-amber-800 border-t border-amber-200">
             Please select or create a MySQL connection to start chatting.
           </div>
        )}
      </div>
    </div>
  );
}
