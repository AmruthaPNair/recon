import { create } from "zustand";
import type { ActivityItem } from "../types/api";

interface ReconState {
  question: string;
  activity: ActivityItem[];
  setQuestion: (question: string) => void;
  addActivity: (item: ActivityItem) => void;
}

export const useReconStore = create<ReconState>((set) => ({
  question: "",
  activity: [],
  setQuestion: (question) => set({ question }),
  addActivity: (item) => set((state) => ({ activity: [item, ...state.activity].slice(0, 8) })),
}));
