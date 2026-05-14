import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { GaugeCard } from "@/components/charts/GaugeCard";
import { TransactionChart } from "@/components/charts/TransactionChart";

const analysis = [
  { month: "Jan", balance: 120 },
  { month: "Feb", balance: 132 },
  { month: "Mar", balance: 128 },
  { month: "Apr", balance: 141 },
  { month: "May", balance: 156 },
  { month: "Jun", balance: 149 },
];

export function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Analytics</h1>
        <p className="mt-1 text-sm text-muted-foreground">Financial analysis graphs and transaction trends.</p>
      </div>
      <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
        <div className="h-72 rounded-md border border-border bg-background p-4">
          <div className="mb-4 text-sm font-medium">Balance trend</div>
          <ResponsiveContainer width="100%" height="85%">
            <LineChart data={analysis}>
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="balance" stroke="#2563eb" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <GaugeCard title="Financial health" value={81} tone="#14b8a6" />
      </div>
      <TransactionChart />
    </div>
  );
}
