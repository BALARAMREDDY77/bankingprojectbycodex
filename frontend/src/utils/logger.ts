import { env } from "@/config/env";

export const logger = {
  info: (message: string, context?: unknown) => {
    if (env.logLevel !== "silent") {
      console.info(message, context);
    }
  },
  error: (message: string, context?: unknown) => {
    console.error(message, context);
  },
};
