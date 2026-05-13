type AppEnvironment = "development" | "staging" | "production" | "test";

export const env = {
  appEnv: (import.meta.env.VITE_APP_ENV ?? "development") as AppEnvironment,
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1",
  logLevel: import.meta.env.VITE_LOG_LEVEL ?? "info",
} as const;
