const alerts = [
  { id: "A-100", severity: "High", message: "Large transaction requires review", status: "Open" },
  { id: "A-101", severity: "Medium", message: "PAN document OCR confidence below threshold", status: "Open" },
  { id: "A-102", severity: "Low", message: "Loan application timeline updated", status: "Acknowledged" },
];

export function AlertsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Alerts center</h1>
        <p className="mt-1 text-sm text-muted-foreground">Security, document, and application alerts.</p>
      </div>
      <div className="rounded-md border border-border bg-background">
        {alerts.map((alert) => (
          <div key={alert.id} className="grid gap-2 border-b border-border p-4 text-sm last:border-b-0 md:grid-cols-[100px_120px_1fr_140px]">
            <span className="font-medium">{alert.id}</span>
            <span>{alert.severity}</span>
            <span className="text-muted-foreground">{alert.message}</span>
            <span>{alert.status}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
