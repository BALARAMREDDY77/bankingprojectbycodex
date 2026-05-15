import { AdminBarChart, AdminLineChart, AdminPieChart } from "@/features/admin/components/AdminCharts";
import { AdminMetricCard } from "@/features/admin/components/AdminMetricCard";
import { adminDashboard } from "@/features/admin/data";

export function AdminOverviewPage() {
  const summary = adminDashboard.summary;
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Observability overview</h1>
        <p className="mt-1 text-sm text-slate-500">Realtime-ready executive view of platform health and AI operations.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <AdminMetricCard label="Open fraud reports" value={String(summary.open_fraud_reports)} detail="Across all banks" />
        <AdminMetricCard label="Critical alerts" value={String(summary.critical_alerts)} detail="Requires active review" />
        <AdminMetricCard label="Suspicious users" value={String(summary.suspicious_users)} detail="Locked or flagged accounts" />
        <AdminMetricCard label="Avg agent latency" value={`${summary.avg_agent_latency_ms} ms`} detail="LangGraph orchestration" />
        <AdminMetricCard label="Failed agent runs" value={String(summary.failed_agent_runs)} detail="Last observation window" />
        <AdminMetricCard label="Security events" value={String(summary.security_events)} detail="Audit log records" />
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <AdminLineChart title="Risk trend" data={adminDashboard.risk_trend} />
        <AdminPieChart title="AI run status" data={adminDashboard.ai.status_distribution} />
        <AdminBarChart title="Agent latency" data={adminDashboard.ai.latency_by_agent} />
      </div>
    </div>
  );
}
