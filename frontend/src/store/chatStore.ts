import { create } from 'zustand';
import type { ChatMessage, ChatSessionSummary } from '../types';

interface ChatState {
  sessionId: number | null;
  messages: ChatMessage[];
  sessions: ChatSessionSummary[];
  isLoading: boolean; // request in flight (start / load history)
  isSending: boolean; // assistant is replying
  error: string | null;
  setSession: (sessionId: number, messages: ChatMessage[]) => void;
  setMessages: (messages: ChatMessage[]) => void;
  addMessage: (message: ChatMessage) => void;
  setSessions: (sessions: ChatSessionSummary[]) => void;
  setLoading: (loading: boolean) => void;
  setSending: (sending: boolean) => void;
  setError: (error: string | null) => void;
  reset: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  sessionId: null,
  messages: [],
  sessions: [],
  isLoading: false,
  isSending: false,
  error: null,
  setSession: (sessionId, messages) => set({ sessionId, messages, error: null }),
  setMessages: (messages) => set({ messages }),
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  setSessions: (sessions) => set({ sessions }),
  setLoading: (isLoading) => set({ isLoading }),
  setSending: (isSending) => set({ isSending }),
  setError: (error) => set({ error }),
  reset: () =>
    set({ sessionId: null, messages: [], isLoading: false, isSending: false, error: null }),
}));
