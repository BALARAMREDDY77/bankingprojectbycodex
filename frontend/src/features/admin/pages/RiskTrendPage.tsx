import { AdminLineChart } from "@/features/admin/components/AdminCharts";
import { adminDashboard } from "@/features/admin/data";

export function RiskTrendPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Risk trend analysis</h1>
        <p className="mt-1 text-sm text-slate-500">Risk movement and fraud report signal changes.</p>
      </div>
      <AdminLineChart title="Risk trend" data={adminDashboard.risk_trend} />
    </div>
  );
}
