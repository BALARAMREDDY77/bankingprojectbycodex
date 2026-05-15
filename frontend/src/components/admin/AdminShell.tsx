import { Activity, Bell, Bot, ClipboardList, Gauge, Landmark, RadioTower, Search, ShieldAlert } from "lucide-react";
import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";

import { cn } from "@/lib/utils";

const adminNav = [
  { to: "/admin", label: "Overview", icon: Activity },
  { to: "/admin/fraud", label: "Fraud analytics", icon: ShieldAlert },
  { to: "/admin/ai", label: "AI metrics", icon: Bot },
  { to: "/admin/traces", label: "Agent traces", icon: ClipboardList },
  { to: "/admin/security", label: "Security events", icon: Bell },
  { to: "/admin/realtime", label: "Realtime alerts", icon: RadioTower },
  { to: "/admin/banks", label: "Bank analytics", icon: Landmark },
  { to: "/admin/risk", label: "Risk trends", icon: Gauge },
];

export function AdminShell({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-950">
      <aside className="fixed inset-y-0 left-0 hidden w-72 border-r border-slate-200 bg-white xl:block">
        <div className="border-b border-slate-200 px-5 py-5">
          <div className="text-base font-semibold">Admin Observability</div>
          <div className="text-xs text-slate-500">Monitoring and analytics</div>
        </div>
        <nav className="space-y-1 px-3 py-4">
          {adminNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/admin"}
              className={({ isActive }) =>
                cn(
                  "flex h-10 items-center gap-3 rounded-md px-3 text-sm font-medium text-slate-600",
                  isActive && "bg-slate-950 text-white",
                )
              }
            >
              <item.icon className="h-4 w-4" />
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <div className="xl:pl-72">
        <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/95 px-4 py-3 backdrop-blur">
          <div className="mx-auto flex max-w-7xl items-center justify-between gap-4">
            <div>
              <div className="text-sm font-semibold">Enterprise monitoring workspace</div>
              <div className="text-xs text-slate-500">Fraud, AI, security, latency, and operational health</div>
            </div>
            <label className="relative hidden md:block">
              <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input className="h-9 w-72 rounded-md border border-slate-200 pl-9 pr-3 text-sm" placeholder="Search traces, users, audits" />
            </label>
          </div>
        </header>
        <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
      </div>
    </div>
  );
}
