export function AdminMetricCard({ label, value, detail }: { label: string; value: string; detail: string }) {
  return (
    <section className="rounded-md border border-slate-200 bg-white p-4">
      <div className="text-sm text-slate-500">{label}</div>
      <div className="mt-2 text-2xl font-semibold text-slate-950">{value}</div>
      <div className="mt-1 text-xs text-slate-500">{detail}</div>
    </section>
  );
}
