import { useCallback } from 'react';
import { chatApi } from '../api/chat';
import { useChatStore } from '../store/chatStore';
import { handleApiError } from '../utils/errors';
import type { BatchPredictionResponse } from '../types';

export const useChat = () => {
  const {
    sessionId,
    messages,
    sessions,
    isLoading,
    isSending,
    error,
    setSession,
    addMessage,
    setSessions,
    setLoading,
    setSending,
    setError,
    reset,
  } = useChatStore();

  // Open a brand-new session seeded with the batch prediction result.
  const startSession = useCallback(
    async (context: BatchPredictionResponse) => {
      setLoading(true);
      setError(null);
      try {
        const res = await chatApi.start(context);
        setSession(res.session_id, res.history);
        return res.session_id;
      } catch (err) {
        setError(handleApiError(err));
        return null;
      } finally {
        setLoading(false);
      }
    },
    [setSession, setLoading, setError]
  );

  // Re-open a past session by id (prediction context lives server-side).
  const openSession = useCallback(
    async (id: number) => {
      setLoading(true);
      setError(null);
      try {
        const res = await chatApi.getSession(id);
        setSession(res.session_id, res.history);
        return res.session_id;
      } catch (err) {
        setError(handleApiError(err));
        return null;
      } finally {
        setLoading(false);
      }
    },
    [setSession, setLoading, setError]
  );

  const sendMessage = useCallback(
    async (content: string) => {
      const trimmed = content.trim();
      if (!trimmed || !sessionId) return;

      addMessage({ role: 'user', content: trimmed });
      setSending(true);
      setError(null);
      try {
        const res = await chatApi.sendMessage(sessionId, trimmed);
        addMessage({ role: 'assistant', content: res.reply });
      } catch (err) {
        setError(handleApiError(err));
      } finally {
        setSending(false);
      }
    },
    [sessionId, addMessage, setSending, setError]
  );

  const fetchSessions = useCallback(async () => {
    try {
      const res = await chatApi.getSessions();
      setSessions(res.sessions);
    } catch (err) {
      setError(handleApiError(err));
    }
  }, [setSessions, setError]);

  const deleteSession = useCallback(
    async (id: number) => {
      try {
        await chatApi.deleteSession(id);
        await chatApi.getSessions().then((r) => setSessions(r.sessions));
        if (id === sessionId) reset();
      } catch (err) {
        setError(handleApiError(err));
      }
    },
    [sessionId, setSessions, setError, reset]
  );

  return {
    sessionId,
    messages,
    sessions,
    isLoading,
    isSending,
    error,
    startSession,
    openSession,
    sendMessage,
    fetchSessions,
    deleteSession,
    reset,
  };
};
