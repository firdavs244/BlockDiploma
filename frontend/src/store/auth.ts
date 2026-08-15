import { create } from "zustand";
import * as authApi from "../api/auth";
import { ACCESS_TOKEN_KEY, REFRESH_TOKEN_KEY } from "../api/client";
import type { UserProfile } from "../types";

interface AuthState {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  loadProfile: () => Promise<void>;
  initialize: () => Promise<void>;
  clearError: () => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,

  login: async (email: string, password: string) => {
    set({ isLoading: true, error: null });
    try {
      const tokens = await authApi.login({ email, password });
      localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
      localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
      await get().loadProfile();
      set({ isAuthenticated: true, isLoading: false });
    } catch {
      set({ error: "Noto'g'ri email yoki parol", isLoading: false });
    }
  },

  logout: () => {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
    set({ user: null, isAuthenticated: false, error: null });
  },

  loadProfile: async () => {
    const profile = await authApi.getProfile();
    set({ user: profile });
  },

  initialize: async () => {
    const token = localStorage.getItem(ACCESS_TOKEN_KEY);
    if (!token) return;
    try {
      await get().loadProfile();
      set({ isAuthenticated: true });
    } catch {
      const refreshTokenStr = localStorage.getItem(REFRESH_TOKEN_KEY);
      if (refreshTokenStr) {
        try {
          const tokens = await authApi.refreshToken(refreshTokenStr);
          localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
          localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
          await get().loadProfile();
          set({ isAuthenticated: true });
        } catch {
          get().logout();
        }
      } else {
        get().logout();
      }
    }
  },

  clearError: () => set({ error: null }),
}));
