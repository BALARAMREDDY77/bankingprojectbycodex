import { create } from "zustand";

type ThemeMode = "light" | "dark" | "system";

type AppState = {
  themeMode: ThemeMode;
  selectedBank: string;
  isAuthenticated: boolean;
  setThemeMode: (themeMode: ThemeMode) => void;
  setSelectedBank: (selectedBank: string) => void;
  signIn: () => void;
  signOut: () => void;
};

export const useAppStore = create<AppState>((set) => ({
  themeMode: "system",
  selectedBank: "northstar-bank",
  isAuthenticated: false,
  setThemeMode: (themeMode) => set({ themeMode }),
  setSelectedBank: (selectedBank) => set({ selectedBank }),
  signIn: () => set({ isAuthenticated: true }),
  signOut: () => set({ isAuthenticated: false }),
}));
