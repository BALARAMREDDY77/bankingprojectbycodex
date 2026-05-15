import { RadioTower } from "lucide-react";
import { useEffect, useState } from "react";

import { connectRealtimeStream, type LiveEvent } from "@/services/realtime-api";

const fallbackEvents: LiveEvent[] = [
  { type: "fraud_analysis_running", status: "running", message: "Fraud analysis running" },
  { type: "alert_created", severity: "high", message: "Suspicious transaction detected" },
  { type: "eligibility_generated", status: "completed", message: "Eligibility generated" },
];

export function RealtimeAlertsPage() {
  const [events, setEvents] = useState<LiveEvent[]>(fallbackEvents);

  useEffect(() => {
    const disconnect = connectRealtimeStream("fraud", (event) => {
      setEvents((current) => [event, ...current].slice(0, 20));
    });
    return disconnect;
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Realtime alerts</h1>
        <p className="mt-1 text-sm text-slate-500">Live fraud feed, processing updates, and dashboard broadcasts.</p>
      </div>
      <section className="rounded-md border border-slate-200 bg-white">
        {events.map((event, index) => (
          <div key={`${event.type}-${index}`} className="flex items-center gap-4 border-b border-slate-200 p-4 last:border-b-0">
            <div className="flex h-9 w-9 items-center justify-center rounded-md bg-slate-950 text-white">
              <RadioTower className="h-4 w-4" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="text-sm font-medium">{event.type}</div>
              <div className="truncate text-xs text-slate-500">{event.message ?? event.status ?? "Live event received"}</div>
            </div>
            <span className="rounded-md border border-slate-200 px-2 py-1 text-xs">{event.severity ?? event.status ?? "live"}</span>
          </div>
        ))}
      </section>
    </div>
  );
}
