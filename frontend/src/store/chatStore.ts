import { create } from 'zustand';
import { chatApi, ChatResponse } from '@/api/chat';

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  response?: ChatResponse;
  isLoading?: boolean;
}

interface ChatState {
  messages: ChatMessage[];
  activeConnectionId: number | null;
  addMessage: (msg: ChatMessage) => void;
  setActiveConnection: (id: number | null) => void;
  askQuestion: (question: string) => Promise<void>;
  clearHistory: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  activeConnectionId: null,

  setActiveConnection: (id) => set({ activeConnectionId: id }),
  addMessage: (msg) => set((state) => ({ messages: [...state.messages, msg] })),
  clearHistory: () => set({ messages: [] }),

  askQuestion: async (question: string) => {
    const userMsgId = Date.now().toString();
    const asstMsgId = (Date.now() + 1).toString();

    // Add User message
    get().addMessage({
      id: userMsgId,
      role: 'user',
      content: question,
    });

    // Add Assistant placeholder (loading)
    get().addMessage({
      id: asstMsgId,
      role: 'assistant',
      content: '',
      isLoading: true,
    });

    try {
      const response = await chatApi.askQuestion({
        question,
        connection_id: get().activeConnectionId,
      });

      // Update Assistant message with result
      set((state) => ({
        messages: state.messages.map((m) =>
          m.id === asstMsgId ? { ...m, isLoading: false, response, content: response.summary || 'Done.' } : m
        ),
      }));
    } catch (error: any) {
      set((state) => ({
        messages: state.messages.map((m) =>
          m.id === asstMsgId
            ? {
                ...m,
                isLoading: false,
                content: error.response?.data?.detail || error.message || 'An error occurred.',
              }
            : m
        ),
      }));
    }
  },
}));
