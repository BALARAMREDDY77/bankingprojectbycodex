import { env } from "@/config/env";

export type LiveEvent = {
  type: string;
  status?: string;
  alert_id?: string;
  severity?: string;
  message?: string;
};

export function connectRealtimeStream(channel: string, onEvent: (event: LiveEvent) => void) {
  const source = new EventSource(`${env.apiBaseUrl}/realtime/streams/${channel}`);
  source.onmessage = (message) => {
    try {
      onEvent(JSON.parse(message.data));
    } catch {
      onEvent({ type: "unparsed_event", message: message.data });
    }
  };
  return () => source.close();
}
