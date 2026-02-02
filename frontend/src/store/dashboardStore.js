import { create } from 'zustand';

const useDashboardStore = create((set) => ({
  filters: {
    status: '',
    search: '',
    ordering: '-created_at',
  },

  setFilters: (newFilters) => set((state) => ({
    filters: { ...state.filters, ...newFilters },
  })),

  resetFilters: () => set({
    filters: {
      status: '',
      search: '',
      ordering: '-created_at',
    },
  }),
}));

export default useDashboardStore;