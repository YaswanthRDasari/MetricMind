import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import axios from 'axios';
import ResultsTabs from './ResultsTabs';

interface Message {
    role: 'user' | 'assistant';
    content: string;
    sql?: string;
    data?: any[];
    evidence?: any[];
}

export default function ChatInterface() {
    const [input, setInput] = useState('');
    const [messages, setMessages] = useState<Message[]>([
        { role: 'assistant', content: "Hello! I'm MetricMind. Ask me a question about your data." }
    ]);
    const [isLoading, setIsLoading] = useState(false);
    const scrollRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const userMsg = input;
        setInput('');
        setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
        setIsLoading(true);

        try {
            // In prod, use standard environment variable
            const response = await axios.post('http://localhost:8000/api/v1/chat', {
                message: userMsg
            });

            const data = response.data;
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: data.response,
                sql: data.sql,
                data: data.data,
                evidence: data.evidence
            }]);
        } catch (error) {
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: "Sorry, something went wrong processing your request."
            }]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-full max-w-5xl mx-auto w-full p-4 lg:p-6">
            {/* Messages Area */}
            <div
                ref={scrollRef}
                className="flex-1 overflow-y-auto space-y-6 mb-6 pr-2 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent"
            >
                {messages.map((msg, idx) => (
                    <div key={idx} className={`flex space-x-4 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                        {msg.role === 'assistant' && (
                            <div className="w-8 h-8 rounded-full bg-blue-500/20 flex items-center justify-center shrink-0 border border-blue-500/30">
                                <Bot size={18} className="text-blue-400" />
                            </div>
                        )}

                        <div className={`max-w-[90%] lg:max-w-[80%] ${msg.role === 'user' ? 'order-1' : 'order-2'}`}>
                            <div className={`p-4 rounded-xl shadow-sm ${msg.role === 'user'
                                    ? 'bg-primary text-primary-foreground'
                                    : 'glass-card border-none bg-black/20'
                                }`}>
                                {msg.role === 'user' ? (
                                    <p>{msg.content}</p>
                                ) : (
                                    <div className="space-y-4">
                                        {/* If there's SQL/Data, use Tabs, else just text */}
                                        {(msg.sql || msg.data) ? (
                                            <ResultsTabs
                                                response={msg.content}
                                                sql={msg.sql}
                                                data={msg.data}
                                                evidence={msg.evidence}
                                            />
                                        ) : (
                                            <p className="whitespace-pre-wrap">{msg.content}</p>
                                        )}
                                    </div>
                                )}
                            </div>
                        </div>

                        {msg.role === 'user' && (
                            <div className="w-8 h-8 rounded-full bg-orange-500/20 flex items-center justify-center shrink-0 border border-orange-500/30">
                                <User size={18} className="text-orange-400" />
                            </div>
                        )}
                    </div>
                ))}
                {isLoading && (
                    <div className="flex space-x-4 justify-start">
                        <div className="w-8 h-8 rounded-full bg-blue-500/20 flex items-center justify-center shrink-0 border border-blue-500/30">
                            <Loader2 size={18} className="text-blue-400 animate-spin" />
                        </div>
                        <div className="p-4 rounded-xl glass-card bg-black/20 flex items-center">
                            <span className="text-muted-foreground text-sm animate-pulse">Analyzing...</span>
                        </div>
                    </div>
                )}
            </div>

            {/* Input Area */}
            <div className="glass-panel p-2">
                <form onSubmit={handleSubmit} className="flex items-center space-x-2">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Ask a question about revenue, productivity, or utilization..."
                        className="flex-1 bg-transparent border-none focus:ring-0 text-white placeholder-muted-foreground px-4 py-3"
                        disabled={isLoading}
                    />
                    <button
                        type="submit"
                        disabled={isLoading || !input.trim()}
                        className="p-3 bg-primary text-primary-foreground rounded-lg hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        <Send size={20} />
                    </button>
                </form>
            </div>
        </div>
    );
}
