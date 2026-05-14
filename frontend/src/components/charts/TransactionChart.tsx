import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const data = [
  { month: "Jan", income: 86, spend: 54 },
  { month: "Feb", income: 92, spend: 61 },
  { month: "Mar", income: 88, spend: 58 },
  { month: "Apr", income: 96, spend: 64 },
  { month: "May", income: 102, spend: 69 },
  { month: "Jun", income: 98, spend: 63 },
];

export function TransactionChart() {
  return (
    <div className="h-72 rounded-md border border-border bg-background p-4">
      <div className="mb-4 text-sm font-medium">Transaction flow</div>
      <ResponsiveContainer width="100%" height="85%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="income" fill="#2563eb" radius={[4, 4, 0, 0]} />
          <Bar dataKey="spend" fill="#14b8a6" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
