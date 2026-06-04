import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { User } from '../types';
import { getAuthToken, removeAuthToken, setAuthToken } from '../utils/auth';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  error: string | null;
  setSession: (token: string, user: User) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  logout: () => void;
  hydrate: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isLoading: false,
      error: null,
      setSession: (token, user) => {
        setAuthToken(token);
        set({ token, user, error: null });
      },
      setLoading: (isLoading) => set({ isLoading }),
      setError: (error) => set({ error }),
      logout: () => {
        removeAuthToken();
        set({ user: null, token: null });
      },
      // Keep the in-memory token in sync with localStorage (interceptor source).
      hydrate: () => {
        const token = getAuthToken();
        set({ token: token ?? null });
      },
    }),
    {
      name: 'smartamr-auth',
      partialize: (state) => ({ token: state.token, user: state.user }),
    }
  )
);
