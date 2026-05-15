import { AdminBarChart, AdminLineChart, AdminPieChart } from "@/features/admin/components/AdminCharts";
import { adminDashboard } from "@/features/admin/data";

export function FraudAnalyticsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Fraud analytics</h1>
        <p className="mt-1 text-sm text-slate-500">Suspicious activity, severity distribution, and review volume.</p>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <AdminLineChart title="Fraud report trend" data={adminDashboard.fraud.trend} />
        <AdminPieChart title="Fraud severity" data={adminDashboard.fraud.by_severity} />
        <AdminBarChart title="Fraud status" data={adminDashboard.fraud.by_status} />
      </div>
    </div>
  );
}
