import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import type { AdminMetricPoint } from "@/services/admin-api";

export function AdminBarChart({ title, data }: { title: string; data: AdminMetricPoint[] }) {
  return (
    <section className="h-72 rounded-md border border-slate-200 bg-white p-4">
      <div className="mb-4 text-sm font-medium">{title}</div>
      <ResponsiveContainer width="100%" height="85%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="label" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="value" fill="#2563eb" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </section>
  );
}

export function AdminLineChart({ title, data }: { title: string; data: AdminMetricPoint[] }) {
  return (
    <section className="h-72 rounded-md border border-slate-200 bg-white p-4">
      <div className="mb-4 text-sm font-medium">{title}</div>
      <ResponsiveContainer width="100%" height="85%">
        <LineChart data={data}>
          <XAxis dataKey="label" />
          <YAxis />
          <Tooltip />
          <Line dataKey="value" stroke="#0f766e" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </section>
  );
}

export function AdminPieChart({ title, data }: { title: string; data: AdminMetricPoint[] }) {
  const colors = ["#2563eb", "#14b8a6", "#f59e0b", "#dc2626"];
  return (
    <section className="h-72 rounded-md border border-slate-200 bg-white p-4">
      <div className="mb-4 text-sm font-medium">{title}</div>
      <ResponsiveContainer width="100%" height="85%">
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="label" innerRadius={48} outerRadius={78}>
            {data.map((item, index) => <Cell key={item.label} fill={colors[index % colors.length]} />)}
          </Pie>
          <Tooltip />
        </PieChart>
      </ResponsiveContainer>
    </section>
  );
}
