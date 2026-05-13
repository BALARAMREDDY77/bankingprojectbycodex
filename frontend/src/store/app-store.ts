import { create } from "zustand";

type ThemeMode = "light" | "dark" | "system";

type AppState = {
  themeMode: ThemeMode;
  setThemeMode: (themeMode: ThemeMode) => void;
};

export const useAppStore = create<AppState>((set) => ({
  themeMode: "system",
  setThemeMode: (themeMode) => set({ themeMode }),
}));
