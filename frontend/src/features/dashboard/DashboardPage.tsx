import { GaugeCard } from "@/components/charts/GaugeCard";
import { MetricCard } from "@/components/charts/MetricCard";
import { ProgressTimeline } from "@/components/charts/ProgressTimeline";
import { TransactionChart } from "@/components/charts/TransactionChart";

export function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <p className="mt-1 text-sm text-muted-foreground">Loan readiness, alerts, documents, and financial activity.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Loan readiness" value="78%" detail="8 points higher than last month" />
        <MetricCard label="Open alerts" value="3" detail="1 high priority item" />
        <MetricCard label="Documents" value="12" detail="2 pending processing" />
        <MetricCard label="Monthly cashflow" value="₹42.4k" detail="Net estimated surplus" />
      </div>
      <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
        <TransactionChart />
        <GaugeCard title="Fraud risk meter" value={22} tone="#14b8a6" />
      </div>
      <section className="rounded-md border border-border bg-background p-4">
        <div className="mb-4 text-sm font-medium">Application progress</div>
        <ProgressTimeline
          steps={[
            { label: "Profile verified", status: "complete" },
            { label: "Documents uploaded", status: "complete" },
            { label: "Eligibility review", status: "current" },
            { label: "Bank decision", status: "upcoming" },
          ]}
        />
      </section>
    </div>
  );
}
