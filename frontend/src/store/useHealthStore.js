import { create } from "zustand";

export const useHealthStore = create((set) => ({
  status: "loading",
  error: null,
  setStatus: (status) => set({ status, error: null }),
  setError: (error) => set({ status: "error", error }),
}));
