import { Cell, Pie, PieChart, ResponsiveContainer } from "recharts";

export function GaugeCard({ title, value, tone }: { title: string; value: number; tone: string }) {
  const data = [
    { name: "value", value },
    { name: "remaining", value: 100 - value },
  ];

  return (
    <section className="rounded-md border border-border bg-background p-4">
      <div className="text-sm font-medium">{title}</div>
      <div className="h-36">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} innerRadius={42} outerRadius={58} dataKey="value" startAngle={180} endAngle={0}>
              <Cell fill={tone} />
              <Cell fill="hsl(var(--muted))" />
            </Pie>
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="-mt-8 text-center text-2xl font-semibold">{value}%</div>
    </section>
  );
}
