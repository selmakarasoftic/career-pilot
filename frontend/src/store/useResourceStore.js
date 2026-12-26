import { create } from "zustand";

export const useResourceStore = create((set) => ({
  applications: [],
  companies: [],
  statuses: [],
  interviews: [],
  deadlines: [],
  loading: false,
  error: null,
  setApplications: (applications) => set({ applications }),
  setCompanies: (companies) => set({ companies }),
  setStatuses: (statuses) => set({ statuses }),
  setInterviews: (interviews) => set({ interviews }),
  setDeadlines: (deadlines) => set({ deadlines }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  clearError: () => set({ error: null }),
  clearResources: () => set({
    applications: [],
    companies: [],
    statuses: [],
    interviews: [],
    deadlines: [],
    loading: false,
    error: null,
  }),
}));
