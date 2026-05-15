const events = [
  { id: "E-810", type: "login_failure", actor: "customer", severity: "medium", time: "12:31" },
  { id: "E-811", type: "access_denied", actor: "employee", severity: "high", time: "12:39" },
  { id: "E-812", type: "token_refresh", actor: "customer", severity: "low", time: "12:44" },
];

export function SecurityEventsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Security event monitoring</h1>
        <p className="mt-1 text-sm text-slate-500">Audit logs, access events, and suspicious user signals.</p>
      </div>
      <div className="rounded-md border border-slate-200 bg-white">
        {events.map((event) => (
          <div key={event.id} className="grid gap-3 border-b border-slate-200 p-4 text-sm last:border-b-0 md:grid-cols-[100px_1fr_140px_120px_100px]">
            <span className="font-medium">{event.id}</span>
            <span>{event.type}</span>
            <span>{event.actor}</span>
            <span>{event.severity}</span>
            <span className="text-slate-500">{event.time}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
