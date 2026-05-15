import { adminDashboard } from "@/features/admin/data";

export function BankAnalyticsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Bank-wise analytics</h1>
        <p className="mt-1 text-sm text-slate-500">Operational and risk distribution by bank.</p>
      </div>
      <div className="rounded-md border border-slate-200 bg-white">
        {adminDashboard.bank_analytics.map((bank) => (
          <div key={bank.bank_name} className="grid gap-3 border-b border-slate-200 p-4 text-sm last:border-b-0 md:grid-cols-[1fr_130px_130px_130px_100px]">
            <span className="font-medium">{bank.bank_name}</span>
            <span>{bank.transactions} txns</span>
            <span>{bank.fraud_reports} fraud</span>
            <span>{bank.loan_applications} loans</span>
            <span>{bank.alerts} alerts</span>
          </div>
        ))}
      </div>
    </div>
  );
}
