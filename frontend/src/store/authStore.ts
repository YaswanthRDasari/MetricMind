import { create } from 'zustand';
import { UserResponse, authApi } from '@/api/auth';

interface AuthState {
  user: UserResponse | null;
  token: string | null;
  isLoading: boolean;
  login: (username: string, pass: string) => Promise<void>;
  logout: () => void;
  fetchUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: localStorage.getItem('metricmind_token'),
  isLoading: true,

  fetchUser: async () => {
    try {
      const user = await authApi.me();
      set({ user, isLoading: false });
    } catch {
      set({ user: null, token: null, isLoading: false });
      localStorage.removeItem('metricmind_token');
    }
  },

  login: async (username: string, pass: string) => {
    const data = await authApi.login(username, pass);
    localStorage.setItem('metricmind_token', data.access_token);
    set({ token: data.access_token });
    const user = await authApi.me();
    set({ user, isLoading: false });
  },

  logout: () => {
    localStorage.removeItem('metricmind_token');
    set({ user: null, token: null });
  },
}));
