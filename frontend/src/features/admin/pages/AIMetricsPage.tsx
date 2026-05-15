import { AdminBarChart, AdminLineChart, AdminPieChart } from "@/features/admin/components/AdminCharts";
import { AdminMetricCard } from "@/features/admin/components/AdminMetricCard";
import { adminDashboard } from "@/features/admin/data";

export function AIMetricsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">AI metrics dashboard</h1>
        <p className="mt-1 text-sm text-slate-500">Latency, confidence, status, and LangSmith tracing posture.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        <AdminMetricCard label="LangSmith" value={adminDashboard.ai.langsmith_enabled ? "Enabled" : "Disabled"} detail={adminDashboard.ai.langsmith_project} />
        <AdminMetricCard label="Avg latency" value={`${adminDashboard.summary.avg_agent_latency_ms} ms`} detail="Across registered agents" />
        <AdminMetricCard label="Failed runs" value={String(adminDashboard.summary.failed_agent_runs)} detail="Needs trace review" />
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <AdminBarChart title="Latency by agent" data={adminDashboard.ai.latency_by_agent} />
        <AdminLineChart title="Confidence trend" data={adminDashboard.ai.confidence_trend} />
        <AdminPieChart title="Execution status" data={adminDashboard.ai.status_distribution} />
      </div>
    </div>
  );
}
