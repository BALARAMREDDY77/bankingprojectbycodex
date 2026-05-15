const traces = [
  { id: "T-1001", agent: "fraud_detection", status: "succeeded", latency: "890 ms", correlation: "req-82a" },
  { id: "T-1002", agent: "risk_scoring", status: "failed", latency: "1240 ms", correlation: "req-91c" },
  { id: "T-1003", agent: "kyc_verification", status: "succeeded", latency: "620 ms", correlation: "req-41f" },
];

export function AgentTracesPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Agent execution traces</h1>
        <p className="mt-1 text-sm text-slate-500">LangGraph and agent trace observability.</p>
      </div>
      <div className="rounded-md border border-slate-200 bg-white">
        {traces.map((trace) => (
          <div key={trace.id} className="grid gap-3 border-b border-slate-200 p-4 text-sm last:border-b-0 md:grid-cols-[100px_1fr_120px_120px_160px]">
            <span className="font-medium">{trace.id}</span>
            <span>{trace.agent}</span>
            <span>{trace.status}</span>
            <span>{trace.latency}</span>
            <span className="text-slate-500">{trace.correlation}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
