import { GaugeCard } from "@/components/charts/GaugeCard";
import { MetricCard } from "@/components/charts/MetricCard";

export function LoanEligibilityPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Loan eligibility</h1>
        <p className="mt-1 text-sm text-muted-foreground">Estimated readiness based on simulated financial indicators.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        <GaugeCard title="Eligibility gauge" value={78} tone="#2563eb" />
        <GaugeCard title="Repayment strength" value={84} tone="#14b8a6" />
        <GaugeCard title="Risk alignment" value={68} tone="#f59e0b" />
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Eligible amount" value="₹8.5L" detail="Subject to bank review" />
        <MetricCard label="Debt ratio" value="31%" detail="Within preferred threshold" />
        <MetricCard label="Document score" value="92%" detail="KYC and income docs available" />
      </div>
    </div>
  );
}
