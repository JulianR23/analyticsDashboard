import { create } from 'zustand';
import { authAPI } from '../api/endpoints/dashboard';

const useAuthStore = create((set) => ({
  isAuthenticated: !!localStorage.getItem('access_token'),
  user: null,
  loading: false,
  error: null,

  login: async (username, password) => {
    set({ loading: true, error: null });
    try {
      const data = await authAPI.login(username, password);
      localStorage.setItem('access_token', data.access);
      localStorage.setItem('refresh_token', data.refresh);
      set({ isAuthenticated: true, loading: false, error: null });
      return true;
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Error al iniciar sesión';
      set({ loading: false, error: errorMessage, isAuthenticated: false });
      return false;
    }
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    set({ isAuthenticated: false, user: null });
  },

  clearError: () => set({ error: null }),
}));

export default useAuthStore;